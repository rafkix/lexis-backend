# app/modules/ielts_listening/services.py

from __future__ import annotations

import random
import string
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .models import (
    AnswerStatusEnum,
    AttemptModeEnum,
    AttemptScopeEnum,
    ListeningAttempt,
    ListeningAttemptAnalysis,
    ListeningQuestionGroup,
    ListeningQuestionOption,
    ListeningSection,
    ListeningSubQuestion,
    ListeningTest,
    ListeningUserAnswer,
    QuestionTypeEnum,
    SubscriptionTierEnum,
)
from .schemas import (
    AttemptAnalysisOut,
    AttemptHistoryOut,
    AttemptResultOut,
    JsonTestImport,
    ListeningTestCreate,
    ProgressOut,
    ProgressPointOut,
    QuestionResultOut,
    QuestionTypeStatOut,
    SectionStatOut,
    StartAttemptIn,
    SubmitAnswersIn,
)

# ══════════════════════════════════════════════════════════════════════
# Band Score table  (Listening — official IELTS scale)
# ══════════════════════════════════════════════════════════════════════

_BAND_TABLE: list[tuple[int, float]] = [
    (39, 9.0), (37, 8.5), (35, 8.0), (32, 7.5), (30, 7.0),
    (26, 6.5), (23, 6.0), (18, 5.5), (16, 5.0), (13, 4.5),
    (10, 4.0), (8, 3.5), (6, 3.0), (4, 2.5), (0, 2.0),
]
_WEAK_THRESHOLD = 60.0

_TIER_RANK: Dict[str, int] = {
    "FREE": 0, "GRANDFATHERED": 0,   # GRANDFATHERED tier is subject to FREE tier quota limits
    "PREMIUM": 1, "PRO": 2,
}


def _gen_id() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


def _band(correct: int) -> float:
    for threshold, band in _BAND_TABLE:
        if correct >= threshold:
            return band
    return 2.0


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _accuracy(correct: int, total: int) -> float:
    return round(correct / total * 100, 1) if total else 0.0


def _tier_rank(tier: str) -> int:
    return _TIER_RANK.get(tier.upper(), 0)


def _assert_sub(user_tier: str, required: str, feature: str) -> None:
    if _tier_rank(user_tier) < _tier_rank(required):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail=f"'{feature}' requires a {required} subscription. Your current tier: {user_tier}.",
        )


# ══════════════════════════════════════════════════════════════════════
# ListeningTestService
# ══════════════════════════════════════════════════════════════════════


class ListeningTestService:

    # ------------------------------------------------------------------
    # CREATE (manual)
    # ------------------------------------------------------------------

    @staticmethod
    async def create_test(db: AsyncSession, data: ListeningTestCreate) -> ListeningTest:
        test = ListeningTest(
            id=_gen_id(),
            title=data.title,
            audio_url=data.audio_url,
            audio_duration_seconds=data.audio_duration_seconds,
            difficulty=data.difficulty,
            is_active=data.is_active,
            is_free=data.is_free,
            question_types=[qt.value for qt in data.question_types],
        )
        db.add(test)
        await db.flush()

        total_q = 0
        for sec_data in data.sections:
            section = ListeningSection(
                test_id=test.id,
                section_number=sec_data.section_number,
                title=sec_data.title,
            )
            db.add(section)
            await db.flush()

            sec_q = 0
            for grp_data in sec_data.question_groups:
                group = ListeningQuestionGroup(
                    section_id=section.id,
                    question_number=grp_data.question_number,
                    type=grp_data.type,
                    question_text=grp_data.question_text,
                    instruction=grp_data.instruction,
                    context=grp_data.context,
                    image_url=grp_data.image_url,
                    diagram_data=grp_data.diagram_data,
                    table_data=grp_data.table_data,
                    points=grp_data.points,
                )
                db.add(group)
                await db.flush()

                for sub in grp_data.sub_questions:
                    db.add(ListeningSubQuestion(
                        group_id=group.id,
                        question_number=sub.question_number,
                        question_text=sub.question_text,
                        correct_answer=sub.correct_answer,
                        explanation=sub.explanation,
                        points=sub.points,
                    ))
                    sec_q += 1

                for opt in grp_data.options:
                    db.add(ListeningQuestionOption(
                        group_id=group.id,
                        option_key=opt.option_key,
                        option_text=opt.option_text,
                        is_correct=opt.is_correct,
                        order_index=opt.order_index,
                        explanation=opt.explanation,
                    ))

            section.total_questions = sec_q
            total_q += sec_q

        test.total_questions = total_q
        await db.commit()
        await db.refresh(test)
        return test

    # ------------------------------------------------------------------
    # JSON IMPORT  (tashqi API dan kelgan part1/part2/part3/part4 formatida)
    # ------------------------------------------------------------------

    @staticmethod
    async def import_from_json(db: AsyncSession, payload: JsonTestImport) -> ListeningTest:
        diff_map = {"EASY": "EASY", "MEDIUM": "MEDIUM", "HARD": "HARD"}
        diff = diff_map.get((payload.difficulty or "MEDIUM").upper(), "MEDIUM")

        test = ListeningTest(
            id=_gen_id(),
            title=payload.title,
            audio_url=payload.audioUrl,
            audio_duration_seconds=payload.audioDurationSeconds,
            difficulty=diff,
            is_active=True,
            is_free=payload.is_free or False,
            question_types=[],
        )
        db.add(test)
        await db.flush()

        types_seen: set[str] = set()
        total_q = 0

        for part_data in [payload.part1, payload.part2, payload.part3, payload.part4]:
            if not part_data:
                continue

            section = ListeningSection(
                test_id=test.id,
                section_number=part_data.section,
                title=part_data.title,
            )
            db.add(section)
            await db.flush()

            sec_q = 0
            for grp in (part_data.questions or []):
                raw_type = (grp.type or "NOTE_COMPLETION").upper()
                try:
                    q_type = QuestionTypeEnum(raw_type)
                except ValueError:
                    q_type = QuestionTypeEnum.NOTE_COMPLETION
                types_seen.add(q_type.value)

                group = ListeningQuestionGroup(
                    section_id=section.id,
                    question_number=grp.questionNumber,
                    type=q_type,
                    question_text=grp.questionText,
                    instruction=grp.instruction,
                    context=grp.context,
                    image_url=grp.imageUrl,
                    diagram_data=str(grp.diagramData) if grp.diagramData else None,
                    table_data=grp.tableData,
                    points=grp.points or 1,
                )
                db.add(group)
                await db.flush()

                for sub in (grp.questions or []):
                    qt = sub.questionText
                    db.add(ListeningSubQuestion(
                        group_id=group.id,
                        question_number=sub.questionNumber,
                        question_text=qt if qt and qt != "----" else None,
                        correct_answer=None,  # admin keyinchalik to'ldiradi
                        points=sub.points or 1,
                    ))
                    sec_q += 1

                for opt in (grp.options or []):
                    clean_text = str(opt.optionText).replace("\\000a", "").strip()
                    db.add(ListeningQuestionOption(
                        group_id=group.id,
                        option_key=opt.optionKey,
                        option_text=clean_text,
                        is_correct=False,
                        order_index=opt.orderIndex or 0,
                    ))

            section.total_questions = sec_q
            total_q += sec_q

        test.total_questions = total_q
        test.question_types = list(types_seen)
        await db.commit()
        await db.refresh(test)
        return test

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    @staticmethod
    async def get_test(db: AsyncSession, test_id: str) -> ListeningTest | None:
        result = await db.execute(
            select(ListeningTest)
            .options(
                selectinload(ListeningTest.sections)
                .selectinload(ListeningSection.question_groups)
                .selectinload(ListeningQuestionGroup.sub_questions),
                selectinload(ListeningTest.sections)
                .selectinload(ListeningSection.question_groups)
                .selectinload(ListeningQuestionGroup.options),
            )
            .where(ListeningTest.id == test_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_tests(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        free_only: bool = False,
        difficulty: Optional[str] = None,
    ) -> list[ListeningTest]:
        q = select(ListeningTest).where(ListeningTest.is_active == True)
        if free_only:
            q = q.where(ListeningTest.is_free == True)
        if difficulty:
            q = q.where(ListeningTest.difficulty == difficulty)
        q = q.offset(skip).limit(limit).order_by(ListeningTest.created_at.desc())
        result = await db.execute(q)
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # UPDATE / DELETE
    # ------------------------------------------------------------------

    @staticmethod
    async def delete_test(db: AsyncSession, test_id: str) -> None:
        test = await ListeningTestService.get_test(db, test_id)
        if not test:
            raise HTTPException(404, "Test not found")
        await db.delete(test)
        await db.commit()

    # ------------------------------------------------------------------
    # ANSWER PATCH  (import dan keyingi to'ldirish)
    # ------------------------------------------------------------------

    @staticmethod
    async def set_correct_answer(
        db: AsyncSession,
        sub_question_id: int,
        correct_answer: str,
        explanation: Optional[str] = None,
    ) -> ListeningSubQuestion:
        res = await db.execute(
            select(ListeningSubQuestion).where(ListeningSubQuestion.id == sub_question_id)
        )
        sub = res.scalar_one_or_none()
        if not sub:
            raise HTTPException(404, "Sub-question not found")
        sub.correct_answer = correct_answer
        if explanation is not None:
            sub.explanation = explanation
        await db.commit()
        return sub

    @staticmethod
    async def set_option_correct(
        db: AsyncSession, option_id: int, is_correct: bool
    ) -> ListeningQuestionOption:
        res = await db.execute(
            select(ListeningQuestionOption).where(ListeningQuestionOption.id == option_id)
        )
        opt = res.scalar_one_or_none()
        if not opt:
            raise HTTPException(404, "Option not found")
        opt.is_correct = is_correct
        await db.commit()
        return opt


# ══════════════════════════════════════════════════════════════════════
# AttemptService
# ══════════════════════════════════════════════════════════════════════


class AttemptService:

    @staticmethod
    async def start(
        db: AsyncSession,
        user_id: UUID,
        test_id: str,
        data: StartAttemptIn,
        user_tier: str,
    ) -> ListeningAttempt:
        # Subscription checks
        if data.mode == AttemptModeEnum.EXAM:
            _assert_sub(user_tier, "PRO", "EXAM mode")
        if data.scope == AttemptScopeEnum.PART:
            _assert_sub(user_tier, "PREMIUM", "PART scope")

        test = await ListeningTestService.get_test(db, test_id)
        if not test or not test.is_active:
            raise HTTPException(404, "Test not found")

        if not test.is_free and _tier_rank(user_tier) < _tier_rank("PREMIUM"):
            raise HTTPException(403, "This test requires a Premium subscription")

        if data.scope == AttemptScopeEnum.PART and not data.section_id:
            raise HTTPException(400, "section_id is required for PART scope")

        # EXAM mode — only one submission allowed
        if data.mode == AttemptModeEnum.EXAM:
            ex = await db.execute(
                select(ListeningAttempt).where(
                    ListeningAttempt.user_id == user_id,
                    ListeningAttempt.test_id == test_id,
                    ListeningAttempt.mode == AttemptModeEnum.EXAM,
                    ListeningAttempt.is_completed == True,
                )
            )
            if ex.scalar_one_or_none():
                raise HTTPException(403, "This test has already been submitted in EXAM mode")

        # Check for existing completed attempt (retake detection)
        prev = await db.execute(
            select(ListeningAttempt).where(
                ListeningAttempt.user_id == user_id,
                ListeningAttempt.test_id == test_id,
                ListeningAttempt.is_completed == True,
            )
        )
        is_retake = prev.first() is not None

        attempt = ListeningAttempt(
            user_id=user_id,
            test_id=test_id,
            section_id=data.section_id,
            mode=data.mode,
            scope=data.scope,
            is_retake=is_retake,
        )
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        return attempt

    @staticmethod
    async def submit(
        db: AsyncSession,
        user_id: UUID,
        attempt_id: int,
        data: SubmitAnswersIn,
    ) -> ListeningAttempt:
        res = await db.execute(
            select(ListeningAttempt)
            .options(selectinload(ListeningAttempt.question_answers))
            .where(
                ListeningAttempt.id == attempt_id,
                ListeningAttempt.user_id == user_id,
            )
        )
        attempt = res.scalar_one_or_none()
        if not attempt:
            raise HTTPException(404, "Attempt not found")
        if attempt.is_completed:
            raise HTTPException(400, "Bu attempt allaqachon topshirilgan")

        sub_ids = [a.sub_question_id for a in data.answers]
        sub_res = await db.execute(
            select(ListeningSubQuestion).where(ListeningSubQuestion.id.in_(sub_ids))
        )
        sub_map: dict[int, ListeningSubQuestion] = {s.id: s for s in sub_res.scalars()}

        correct = incorrect = unanswered = 0
        for ans in data.answers:
            sub = sub_map.get(ans.sub_question_id)
            if not sub:
                continue
            given = (ans.given_answer or "").strip().lower()
            correct_a = (sub.correct_answer or "").strip().lower()

            if not given:
                st = AnswerStatusEnum.UNANSWERED; unanswered += 1
            elif given == correct_a:
                st = AnswerStatusEnum.CORRECT; correct += 1
            else:
                st = AnswerStatusEnum.INCORRECT; incorrect += 1

            db.add(ListeningUserAnswer(
                attempt_id=attempt.id,
                sub_question_id=sub.id,
                given_answer=ans.given_answer,
                status=st,
                answered_at=_utcnow(),
            ))

        total = correct + incorrect + unanswered
        attempt.is_completed    = True
        attempt.finished_at     = _utcnow()
        attempt.total_questions  = total
        attempt.correct_count   = correct
        attempt.incorrect_count = incorrect
        attempt.unanswered_count = unanswered
        attempt.score_percent   = _accuracy(correct, total)
        attempt.band_score      = _band(correct)
        attempt.time_spent_sec  = data.time_spent_sec

        await db.commit()
        await db.refresh(attempt)
        await AnalysisService.create_for_attempt(db, attempt)
        return attempt

    @staticmethod
    async def get_result(
        db: AsyncSession, user_id: UUID, attempt_id: int
    ) -> AttemptResultOut:
        res = await db.execute(
            select(ListeningAttempt)
            .options(
                selectinload(ListeningAttempt.question_answers)
                .selectinload(ListeningUserAnswer.sub_question)
                .selectinload(ListeningSubQuestion.group)
                .selectinload(ListeningQuestionGroup.section),
            )
            .where(
                ListeningAttempt.id == attempt_id,
                ListeningAttempt.user_id == user_id,
                ListeningAttempt.is_completed == True,
            )
        )
        attempt = res.scalar_one_or_none()
        if not attempt:
            raise HTTPException(404, "Result not found")

        q_results: list[QuestionResultOut] = []
        sec_data: dict[int, dict] = defaultdict(lambda: {"c": 0, "i": 0, "u": 0, "t": 0, "title": ""})
        type_data: dict[str, dict] = defaultdict(lambda: {"c": 0, "i": 0, "u": 0, "t": 0})

        for ua in attempt.question_answers:
            sub = ua.sub_question
            sec_num = sub.group.section.section_number if sub.group and sub.group.section else 0
            q_type = sub.group.type.value if sub.group else "UNKNOWN"

            sec_data[sec_num]["t"] += 1
            sec_data[sec_num]["title"] = sub.group.section.title if sub.group and sub.group.section else ""
            type_data[q_type]["t"] += 1

            if ua.status == AnswerStatusEnum.CORRECT:
                sec_data[sec_num]["c"] += 1; type_data[q_type]["c"] += 1
            elif ua.status == AnswerStatusEnum.INCORRECT:
                sec_data[sec_num]["i"] += 1; type_data[q_type]["i"] += 1
            else:
                sec_data[sec_num]["u"] += 1; type_data[q_type]["u"] += 1

            q_results.append(QuestionResultOut(
                sub_question_id=sub.id,
                question_number=sub.question_number,
                given_answer=ua.given_answer,
                correct_answer=sub.correct_answer,
                status=ua.status,
                points=sub.points,
                section_number=sec_num,
            ))

        section_stats = [
            SectionStatOut(
                section_number=s, title=d["title"],
                correct=d["c"], incorrect=d["i"], unanswered=d["u"], total=d["t"],
                accuracy_pct=_accuracy(d["c"], d["t"]),
            ) for s, d in sorted(sec_data.items())
        ]
        type_stats = [
            QuestionTypeStatOut(
                question_type=qt,
                correct=d["c"], incorrect=d["i"], unanswered=d["u"], total=d["t"],
                accuracy_pct=_accuracy(d["c"], d["t"]),
            ) for qt, d in type_data.items()
        ]

        return AttemptResultOut(
            attempt_id=attempt.id, test_id=attempt.test_id,
            mode=attempt.mode, scope=attempt.scope,
            total_questions=attempt.total_questions,
            correct_count=attempt.correct_count, incorrect_count=attempt.incorrect_count,
            unanswered_count=attempt.unanswered_count,
            score_percent=attempt.score_percent, band_score=attempt.band_score,
            time_spent_sec=attempt.time_spent_sec,
            started_at=attempt.started_at, finished_at=attempt.finished_at,
            question_results=q_results,
            section_stats=section_stats, question_type_stats=type_stats,
        )

    @staticmethod
    async def user_history(
        db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> list[AttemptHistoryOut]:
        res = await db.execute(
            select(ListeningAttempt)
            .options(selectinload(ListeningAttempt.test))
            .where(
                ListeningAttempt.user_id == user_id,
                ListeningAttempt.is_completed == True,
            )
            .order_by(ListeningAttempt.started_at.desc())
            .offset(skip).limit(limit)
        )
        return [
            AttemptHistoryOut(
                attempt_id=a.id, test_id=a.test_id,
                test_title=a.test.title if a.test else "",
                mode=a.mode, scope=a.scope, is_retake=a.is_retake,
                total_questions=a.total_questions, correct_count=a.correct_count,
                score_percent=a.score_percent, band_score=a.band_score,
                started_at=a.started_at, finished_at=a.finished_at,
                is_completed=a.is_completed,
            ) for a in res.scalars().all()
        ]

    @staticmethod
    async def all_history(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 50,
        user_id: Optional[UUID] = None,
    ) -> list[dict]:
        q = (
            select(ListeningAttempt)
            .options(selectinload(ListeningAttempt.test))
            .where(ListeningAttempt.is_completed == True)
            .order_by(ListeningAttempt.started_at.desc())
        )
        if user_id:
            q = q.where(ListeningAttempt.user_id == user_id)
        q = q.offset(skip).limit(limit)
        res = await db.execute(q)
        return [
            {
                "attempt_id": a.id, "test_id": a.test_id,
                "test_title": a.test.title if a.test else "",
                "user_id": str(a.user_id),
                "mode": a.mode.value, "scope": a.scope.value, "is_retake": a.is_retake,
                "correct_count": a.correct_count, "total_questions": a.total_questions,
                "score_percent": a.score_percent, "band_score": a.band_score,
                "started_at": a.started_at.isoformat() if a.started_at else None,
            } for a in res.scalars().all()
        ]


# ══════════════════════════════════════════════════════════════════════
# AnalysisService
# ══════════════════════════════════════════════════════════════════════


class AnalysisService:

    @staticmethod
    async def create_for_attempt(
        db: AsyncSession, attempt: ListeningAttempt
    ) -> ListeningAttemptAnalysis:
        res = await db.execute(
            select(ListeningUserAnswer)
            .options(
                selectinload(ListeningUserAnswer.sub_question)
                .selectinload(ListeningSubQuestion.group)
                .selectinload(ListeningQuestionGroup.section),
            )
            .where(ListeningUserAnswer.attempt_id == attempt.id)
        )
        answers = res.scalars().all()

        type_bd: dict[str, dict] = defaultdict(lambda: {"correct": 0, "incorrect": 0, "unanswered": 0, "total": 0})
        sec_bd:  dict[str, dict] = defaultdict(lambda: {"correct": 0, "incorrect": 0, "unanswered": 0, "total": 0, "title": ""})
        per_q: list[dict] = []

        for ua in answers:
            sub = ua.sub_question
            qt = sub.group.type.value if sub.group else "UNKNOWN"
            sec = str(sub.group.section.section_number) if sub.group and sub.group.section else "0"

            type_bd[qt]["total"] += 1
            sec_bd[sec]["total"] += 1
            sec_bd[sec]["title"] = sub.group.section.title if sub.group and sub.group.section else ""

            if ua.status == AnswerStatusEnum.CORRECT:
                type_bd[qt]["correct"] += 1; sec_bd[sec]["correct"] += 1
            elif ua.status == AnswerStatusEnum.INCORRECT:
                type_bd[qt]["incorrect"] += 1; sec_bd[sec]["incorrect"] += 1
            else:
                type_bd[qt]["unanswered"] += 1; sec_bd[sec]["unanswered"] += 1

            per_q.append({
                "question_number": sub.question_number, "section": int(sec),
                "type": qt, "given_answer": ua.given_answer,
                "correct_answer": sub.correct_answer,
                "status": ua.status.value, "points": sub.points,
            })

        for d in type_bd.values():
            d["accuracy_pct"] = _accuracy(d["correct"], d["total"])
        for d in sec_bd.values():
            d["accuracy_pct"] = _accuracy(d["correct"], d["total"])

        weak = [qt for qt, d in type_bd.items() if d["accuracy_pct"] < _WEAK_THRESHOLD]
        avg_t = round(attempt.time_spent_sec / attempt.total_questions, 1) \
            if attempt.time_spent_sec and attempt.total_questions else None

        analysis = ListeningAttemptAnalysis(
            attempt_id=attempt.id,
            question_type_breakdown=dict(type_bd),
            section_breakdown=dict(sec_bd),
            weak_question_types=weak,
            per_question_detail=per_q,
            avg_time_per_question_sec=avg_t,
        )
        db.add(analysis)
        await db.commit()
        await db.refresh(analysis)
        return analysis

    @staticmethod
    async def get_analysis(
        db: AsyncSession, user_id: UUID, attempt_id: int
    ) -> ListeningAttemptAnalysis:
        res = await db.execute(
            select(ListeningAttemptAnalysis)
            .join(ListeningAttempt)
            .where(
                ListeningAttemptAnalysis.attempt_id == attempt_id,
                ListeningAttempt.user_id == user_id,
            )
        )
        a = res.scalar_one_or_none()
        if not a:
            raise HTTPException(404, "Analysis not found")
        return a

    @staticmethod
    async def admin_get_analysis(
        db: AsyncSession, attempt_id: int
    ) -> ListeningAttemptAnalysis:
        """Admin: get analysis without user ownership check."""
        res = await db.execute(
            select(ListeningAttemptAnalysis).where(
                ListeningAttemptAnalysis.attempt_id == attempt_id
            )
        )
        a = res.scalar_one_or_none()
        if not a:
            raise HTTPException(404, "Analysis not found")
        return a


# ══════════════════════════════════════════════════════════════════════
# ProgressService
# ══════════════════════════════════════════════════════════════════════


class ProgressService:

    @staticmethod
    async def get_progress(
        db: AsyncSession, user_id: UUID, test_id: str
    ) -> ProgressOut:
        test_res = await db.execute(select(ListeningTest).where(ListeningTest.id == test_id))
        test = test_res.scalar_one_or_none()
        if not test:
            raise HTTPException(404, "Test not found")

        res = await db.execute(
            select(ListeningAttempt)
            .where(
                ListeningAttempt.user_id == user_id,
                ListeningAttempt.test_id == test_id,
                ListeningAttempt.is_completed == True,
                ListeningAttempt.band_score.isnot(None),
            )
            .order_by(ListeningAttempt.started_at)
        )
        return ProgressOut(
            test_id=test_id,
            test_title=test.title,
            attempts=[
                ProgressPointOut(
                    date=a.started_at.date().isoformat(),
                    band_score=a.band_score or 0.0,
                    correct_count=a.correct_count,
                    total_questions=a.total_questions,
                ) for a in res.scalars().all()
            ],
        )
