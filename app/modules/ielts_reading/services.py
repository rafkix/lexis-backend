<<<<<<< HEAD
# app/modules/ielts_reading/services.py

from __future__ import annotations

import random
import string
from collections import defaultdict
from datetime import datetime, timezone
=======
# app/modules/ielts/reading/services.py

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import random
import string
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from typing import Dict, List, Optional
from uuid import UUID

from fastapi import HTTPException, status
<<<<<<< HEAD
from sqlalchemy import select, func as sa_func
=======
from sqlalchemy import select
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .models import (
    AnswerStatusEnum,
<<<<<<< HEAD
    AttemptModeEnum,
    AttemptScopeEnum,
    ReadingAttempt,
    ReadingAttemptAnalysis,
    ReadingPassage,
    ReadingQuestionGroup,
    ReadingQuestionOption,
    ReadingSubQuestion,
    ReadingTest,
    ReadingUserAnswer,
    QuestionTypeEnum,
    SubscriptionTierEnum,
=======
    AttemptAnalysis,
    AttemptModeEnum,
    AttemptScopeEnum,
    QuestionGroup,
    QuestionOption,
    QuestionTypeEnum,
    ReadingPart,
    ReadingTest,
    SubQuestion,
    SubscriptionTierEnum,
    UserQuestionAnswer,
    UserRoleEnum,
    UserTestAttempt,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
from .schemas import (
    AttemptAnalysisOut,
    AttemptHistoryOut,
    AttemptResultOut,
<<<<<<< HEAD
    JsonTestImport,
    ReadingTestCreate,
=======
    PartStatOut,
    PerQuestionDetailOut,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    ProgressOut,
    ProgressPointOut,
    QuestionResultOut,
    QuestionTypeStatOut,
<<<<<<< HEAD
    PassageStatOut,
    StartAttemptIn,
    SubmitAnswersIn,
)

# ══════════════════════════════════════════════════════════════════════
# Band Score table  (Reading — official IELTS scale)
=======
    ReadingTestCreate,
    SubmitAnswersIn,
    WeakTypeProgressOut,
)


# ══════════════════════════════════════════════════════════════════════
# IELTS Band Score table  (Academic Reading — official scale)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
# ══════════════════════════════════════════════════════════════════════

_BAND_TABLE: list[tuple[int, float]] = [
    (39, 9.0),
    (37, 8.5),
    (35, 8.0),
    (33, 7.5),
    (30, 7.0),
    (27, 6.5),
    (23, 6.0),
    (19, 5.5),
    (15, 5.0),
    (13, 4.5),
    (10, 4.0),
    (8, 3.5),
    (6, 3.0),
    (4, 2.5),
    (0, 2.0),
]
<<<<<<< HEAD
_WEAK_THRESHOLD = 60.0

_TIER_RANK: Dict[str, int] = {
    "FREE": 0,
    "GRANDFATHERED": 0,
    "PREMIUM": 1,
    "PRO": 2,
}


def _gen_id() -> str:
    return str(random.randint(10_000_000, 99_999_999))


def _band(correct: int) -> float:
=======

_WEAK_THRESHOLD = 60.0  # accuracy % dan past bo'lsa "zaif" hisoblanadi


def _generate_test_id() -> str:
    """8 xonali tasodifiy alfanumerik ID (harf + raqam aralash)."""
    chars = string.ascii_uppercase + string.digits  # A-Z, 0-9
    return "".join(random.choices(chars, k=8))


def _calculate_band(correct: int) -> float:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    for threshold, band in _BAND_TABLE:
        if correct >= threshold:
            return band
    return 2.0


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _accuracy(correct: int, total: int) -> float:
    return round(correct / total * 100, 1) if total else 0.0


<<<<<<< HEAD
def _tier_rank(tier: str) -> int:
    return _TIER_RANK.get(tier.upper(), 0)


def _assert_sub(user_tier: str, required: str, feature: str) -> None:
    if _tier_rank(user_tier) < _tier_rank(required):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail=f"'{feature}' requires a {required} subscription. Your current tier: {user_tier}.",
=======
# ══════════════════════════════════════════════════════════════════════
# Subscription permission helpers
# ══════════════════════════════════════════════════════════════════════

# Tier ierarxiyasi: PRO > PREMIUM > FREE
_TIER_RANK: Dict[SubscriptionTierEnum, int] = {
    SubscriptionTierEnum.FREE: 0,
    SubscriptionTierEnum.PREMIUM: 1,
    SubscriptionTierEnum.PRO: 2,
}


def _tier_gte(user_tier: SubscriptionTierEnum, required: SubscriptionTierEnum) -> bool:
    """Foydalanuvchi daraja talab qilingan darajaga teng yoki yuqorimi."""
    return _TIER_RANK[user_tier] >= _TIER_RANK[required]


def _assert_subscription(
    user_tier: SubscriptionTierEnum,
    required: SubscriptionTierEnum,
    feature_name: str,
) -> None:
    """Talab qilingan darajaga ega bo'lmasa HTTP 403 ko'taradi."""
    if not _tier_gte(user_tier, required):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                f"'{feature_name}' xususiyati {required.value} obuna talab qiladi. "
                f"Sizning darajangiz: {user_tier.value}."
            ),
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        )


# ══════════════════════════════════════════════════════════════════════
# ReadingTestService
# ══════════════════════════════════════════════════════════════════════


class ReadingTestService:
<<<<<<< HEAD
    # ------------------------------------------------------------------
    # CREATE (manual)
    # ------------------------------------------------------------------
=======
    # ──────────────────────────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────────────────────────
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    @staticmethod
    async def create_test(db: AsyncSession, data: ReadingTestCreate) -> ReadingTest:
        test = ReadingTest(
<<<<<<< HEAD
            id=_gen_id(),
            title=data.title,
            difficulty=data.difficulty,
            is_active=data.is_active,
            is_free=data.is_free,
            total_questions=data.total_questions,
            time_limit_min=data.time_limit_min,
=======
            global_title=data.global_title,
            is_active=data.is_active,
            is_free=data.is_free,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            question_types=[qt.value for qt in data.question_types],
        )
        db.add(test)
        await db.flush()

<<<<<<< HEAD
        for p_data in data.passages:
            passage = ReadingPassage(
                test_id=test.id,
                passage_number=p_data.passage_number,
                title=p_data.title,
                content=p_data.content,
                image_url=p_data.image_url,
                word_count=p_data.word_count,
            )
            db.add(passage)
            await db.flush()

            for g_data in p_data.question_groups:
                group = ReadingQuestionGroup(
                    passage_id=passage.id,
                    question_number=g_data.question_number,
                    type=g_data.type,
                    question_text=g_data.question_text,
                    instruction=g_data.instruction,
                    context=g_data.context,
                    image_url=g_data.image_url,
                    diagram_data=g_data.diagram_data,
                    table_data=g_data.table_data,
                    points=g_data.points,
=======
        for part_data in data.parts:
            part = ReadingPart(
                test_id=test.id,
                part=part_data.part,
                title=part_data.title,
                content=part_data.content,
                time_limit_minutes=part_data.time_limit_minutes,
                difficulty=part_data.difficulty,
                is_active=part_data.is_active,
                total_questions=part_data.total_questions,
            )
            db.add(part)
            
            await db.flush()

            for g_data in part_data.question_groups:
                group = QuestionGroup(
                    part_id=part.id,
                    question_number=g_data.question_number,
                    type=g_data.type,
                    instruction=g_data.instruction,
                    question_text=g_data.question_text,
                    context=g_data.context,
                    heading_options=getattr(g_data, "heading_options", None),
                    table_data=getattr(g_data, "table_data", None),
                    points=g_data.points,
                    is_active=g_data.is_active,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                )
                db.add(group)
                await db.flush()

<<<<<<< HEAD
                for sq_data in g_data.sub_questions:
                    db.add(
                        ReadingSubQuestion(
                            group_id=group.id,
                            question_number=sq_data.question_number,
                            question_text=sq_data.question_text,
                            correct_answer=sq_data.correct_answer,
                            explanation=sq_data.explanation,
                            points=sq_data.points,
                        )
                    )

                for opt_data in g_data.options:
                    db.add(
                        ReadingQuestionOption(
                            group_id=group.id,
                            option_key=opt_data.option_key,
                            option_text=opt_data.option_text,
                            order_index=opt_data.order_index,
                            is_correct=opt_data.is_correct,
                            explanation=opt_data.explanation,
=======
                for sq in g_data.sub_questions:
                    db.add(
                        SubQuestion(
                            group_id=group.id,
                            question_number=sq.question_number,
                            question_text=sq.question_text,
                            correct_answer=sq.correct_answer,
                            explanation=sq.explanation,
                            from_passage=sq.from_passage,
                            points=sq.points,
                        )
                    )

                for opt in g_data.options:
                    db.add(
                        QuestionOption(
                            group_id=group.id,
                            option_key=opt.option_key,
                            option_text=opt.option_text,
                            is_correct=opt.is_correct,
                            order_index=opt.order_index,
                            explanation=opt.explanation,
                            from_passage=opt.from_passage,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                        )
                    )

        await db.commit()
<<<<<<< HEAD
        await db.refresh(test)
        return test

    # ------------------------------------------------------------------
    # IMPORT from external JSON
    # ------------------------------------------------------------------

    @staticmethod
    async def import_from_json(
        db: AsyncSession, payload: JsonTestImport
    ) -> ReadingTest:
        difficulty = (payload.difficulty or "MEDIUM").upper()
        test = ReadingTest(
            id=_gen_id(),
            title=payload.title,
            difficulty=difficulty,
            total_questions=payload.totalQuestions or 40,
            time_limit_min=payload.timeLimitMin or 60,
            is_free=payload.is_free or False,
            question_types=[],
        )
        db.add(test)
        await db.flush()

        qt_set: set[str] = set()
        passages_raw = [payload.passage1, payload.passage2, payload.passage3]

        for p_raw in passages_raw:
            if not p_raw:
                continue
            passage = ReadingPassage(
                test_id=test.id,
                passage_number=p_raw.passageNumber,
                title=p_raw.title,
                content=p_raw.content,
                image_url=p_raw.imageUrl,
                word_count=p_raw.wordCount,
            )
            db.add(passage)
            await db.flush()

            for g_raw in p_raw.questions or []:
                q_type_str = (g_raw.type or "SHORT_ANSWER").upper()
                try:
                    q_type = QuestionTypeEnum(q_type_str)
                except ValueError:
                    q_type = QuestionTypeEnum.SHORT_ANSWER
                qt_set.add(q_type.value)

                group = ReadingQuestionGroup(
                    passage_id=passage.id,
                    question_number=g_raw.questionNumber,
                    type=q_type,
                    question_text=g_raw.questionText,
                    instruction=g_raw.instruction,
                    context=g_raw.context,
                    image_url=g_raw.imageUrl,
                    diagram_data=str(g_raw.diagramData) if g_raw.diagramData else None,
                    table_data=g_raw.tableData,
                    points=g_raw.points,
                )
                db.add(group)
                await db.flush()

                for sq_raw in g_raw.questions or []:
                    db.add(
                        ReadingSubQuestion(
                            group_id=group.id,
                            question_number=sq_raw.questionNumber,
                            question_text=sq_raw.questionText,
                            correct_answer=sq_raw.correctAnswer,
                            explanation=sq_raw.explanation,
                            points=sq_raw.points,
                        )
                    )

                for opt_raw in g_raw.options or []:
                    db.add(
                        ReadingQuestionOption(
                            group_id=group.id,
                            option_key=opt_raw.optionKey,
                            option_text=opt_raw.optionText,
                            order_index=opt_raw.orderIndex,
                            is_correct=opt_raw.isCorrect,
                        )
                    )

        test.question_types = list(qt_set)
        await db.commit()
        await db.refresh(test)
        return test

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    @staticmethod
    async def list_tests(
        db: AsyncSession,
        skip: int,
        limit: int,
        free_only: bool,
        difficulty: Optional[str],
    ) -> list[ReadingTest]:
        q = select(ReadingTest).where(ReadingTest.is_active == True)
        if free_only:
            q = q.where(ReadingTest.is_free == True)
        if difficulty:
            q = q.where(ReadingTest.difficulty == difficulty.upper())
        q = q.offset(skip).limit(limit).order_by(ReadingTest.created_at.desc())
        result = await db.execute(q)
        return list(result.scalars().all())

    @staticmethod
    async def get_test(db: AsyncSession, test_id: str) -> ReadingTest | None:
        result = await db.execute(
            select(ReadingTest)
            .where(ReadingTest.id == test_id)
            .options(
                selectinload(ReadingTest.passages)
                .selectinload(ReadingPassage.question_groups)
                .selectinload(ReadingQuestionGroup.sub_questions),
                selectinload(ReadingTest.passages)
                .selectinload(ReadingPassage.question_groups)
                .selectinload(ReadingQuestionGroup.options),
            )
        )
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # DELETE (soft via is_active)
    # ------------------------------------------------------------------

    @staticmethod
    async def delete_test(db: AsyncSession, test_id: str) -> None:
        test = await ReadingTestService.get_test(db, test_id)
        if not test:
            raise HTTPException(404, "Test not found")
        test.is_active = False
        await db.commit()

    # ------------------------------------------------------------------
    # Answer/option patching
    # ------------------------------------------------------------------

    @staticmethod
    async def set_correct_answer(
        db: AsyncSession,
        sub_question_id: int,
        correct_answer: str,
        explanation: Optional[str],
    ) -> None:
        result = await db.execute(
            select(ReadingSubQuestion).where(ReadingSubQuestion.id == sub_question_id)
        )
        sq = result.scalar_one_or_none()
        if not sq:
            raise HTTPException(404, "SubQuestion not found")
        sq.correct_answer = correct_answer
        if explanation is not None:
            sq.explanation = explanation
        await db.commit()

    @staticmethod
    async def set_option_correct(
        db: AsyncSession, option_id: int, is_correct: bool
    ) -> None:
        result = await db.execute(
            select(ReadingQuestionOption).where(ReadingQuestionOption.id == option_id)
        )
        opt = result.scalar_one_or_none()
        if not opt:
            raise HTTPException(404, "Option not found")
        opt.is_correct = is_correct
        await db.commit()

=======

        result = await db.execute(
            select(ReadingTest)
            .options(
                selectinload(ReadingTest.parts).options(
                    selectinload(ReadingPart.question_groups).options(
                        selectinload(QuestionGroup.sub_questions),
                        selectinload(QuestionGroup.options),
                    )
                )
            )
            .where(ReadingTest.id == test.id)
        )
        return result.scalar_one()

    # ──────────────────────────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def get_test(
        db: AsyncSession,
        test_id: str,
        user_tier: SubscriptionTierEnum = SubscriptionTierEnum.FREE,
    ) -> ReadingTest:
        """
        Testni qaytaradi.
        Agar test is_free=False bo'lsa va foydalanuvchi FREE bo'lsa → 403.
        """
        result = await db.execute(
            select(ReadingTest)
            .options(
                selectinload(ReadingTest.parts).options(
                    selectinload(ReadingPart.question_groups).options(
                        selectinload(QuestionGroup.sub_questions),
                        selectinload(QuestionGroup.options),
                    )
                )
            )
            .where(
                ReadingTest.id == test_id,
                ReadingTest.is_active == True,
            )
        )
        test = result.scalar_one_or_none()
        if not test:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Test not found.")

        # Obuna tekshiruvi
        if not test.is_free and user_tier == SubscriptionTierEnum.FREE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Bu test PREMIUM yoki PRO obuna talab qiladi. "
                    "Tekin testlarni ko'rish uchun is_free=true filtrlang."
                ),
            )
        return test

    @staticmethod
    async def list_tests(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        user_tier: SubscriptionTierEnum = SubscriptionTierEnum.FREE,
        question_type_filter: Optional[QuestionTypeEnum] = None,
        free_only: bool = False,
    ):
        """
        Aktiv testlar ro'yxatini qaytaradi.

        - user_tier=FREE  → faqat is_free=True testlar
        - question_type_filter → JSON array ichida ushbu type bor testlar
        - free_only=True  → majburan faqat tekin testlar (FREE tier uchun avtomatik)
        """
        query = (
            select(ReadingTest)
            .options(selectinload(ReadingTest.parts))
            .where(ReadingTest.is_active == True)
        )

        # FREE foydalanuvchilar faqat tekin testlarni ko'ra oladi
        if user_tier == SubscriptionTierEnum.FREE or free_only:
            query = query.where(ReadingTest.is_free == True)

        # Question type bo'yicha filtrlash (JSON array contains)
        if question_type_filter is not None:
            # PostgreSQL JSON array ichida qidirish
            query = query.where(
                ReadingTest.question_types.contains([question_type_filter.value])
            )

        result = await db.execute(query.offset(skip).limit(limit))
        return list(result.scalars().all())

    # ──────────────────────────────────────────────────────────────────
    # DELETE (soft)
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def delete_test(db: AsyncSession, test_id: str) -> None:
        """Soft-deletes a test. Access control: ADMIN only (enforced in router)."""
        # Admin uchun obuna tekshiruvi kerak emas
        result = await db.execute(
            select(ReadingTest).where(
                ReadingTest.id == test_id,
                ReadingTest.is_active == True,
            )
        )
        test = result.scalar_one_or_none()
        if not test:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Test not found.")
        test.is_active = False
        await db.commit()

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

# ══════════════════════════════════════════════════════════════════════
# AttemptService
# ══════════════════════════════════════════════════════════════════════


class AttemptService:
<<<<<<< HEAD
=======
    # ──────────────────────────────────────────────────────────────────
    # START
    # ──────────────────────────────────────────────────────────────────

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    @staticmethod
    async def start(
        db: AsyncSession,
        user_id: UUID,
        test_id: str,
<<<<<<< HEAD
        payload: StartAttemptIn,
        user_tier: str,
        # FIX #1: is_retake router tomonidan hisoblanib uzatiladi —
        # bu yerda ikkinchi marta DB query qilmaymiz.
        is_retake: bool = False,
    ) -> ReadingAttempt:
        # EXAM mode requires PRO tier
        if payload.mode == AttemptModeEnum.EXAM:
            _assert_sub(user_tier, "PRO", "EXAM mode")

        # PART scope requires PREMIUM or PRO tier
        if payload.scope == AttemptScopeEnum.PART:
            _assert_sub(user_tier, "PREMIUM", "PART scope")
            if not payload.passage_id:
                raise HTTPException(400, "passage_id is required for PART scope")

        test = await ReadingTestService.get_test(db, test_id)
        if not test or not test.is_active:
            raise HTTPException(404, "Test not found")

        if not test.is_free and _tier_rank(user_tier) == 0:
            raise HTTPException(403, "This test requires Premium subscription")

        attempt = ReadingAttempt(
            user_id=user_id,
            test_id=test_id,
            passage_id=payload.passage_id,
            mode=payload.mode,
            scope=payload.scope,
            is_retake=is_retake,
=======
        mode: AttemptModeEnum = AttemptModeEnum.PRACTICE,
        scope: AttemptScopeEnum = AttemptScopeEnum.FULL,
        part_id: Optional[int] = None,
        user_tier: SubscriptionTierEnum = SubscriptionTierEnum.FREE,
    ) -> UserTestAttempt:
        """
        Yangi attempt yaratadi.

        Obuna qoidalari:
          FREE    → faqat PRACTICE + FULL scope, faqat is_free testlar
          PREMIUM → PRACTICE + FULL yoki PART scope, barcha testlar
          PRO     → hammasi + EXAM mode

        EXAM mode qoidasi:
          Bir xil testga faqat 1 marta EXAM attempt (xoh tugallangan, xoh yo'q).
          Boshlangan EXAM attemptni davom ettirish uchun mavjud attempt_id qaytariladi.
        """
        # ── Obuna tekshiruvlari ────────────────────────────────────────

        # 1) EXAM mode — PRO only
        if mode == AttemptModeEnum.EXAM:
            _assert_subscription(user_tier, SubscriptionTierEnum.PRO, "EXAM mode")

        # 2) PART scope — PREMIUM+ only
        if scope == AttemptScopeEnum.PART:
            _assert_subscription(
                user_tier, SubscriptionTierEnum.PREMIUM, "Part-level attempt"
            )

        # 3) Test mavjud va obunaga mos ekanini tekshir
        test = await ReadingTestService.get_test(db, test_id, user_tier=user_tier)

        # 4) PART scope: part_id testga tegishli ekanini tekshir
        if scope == AttemptScopeEnum.PART:
            if part_id is None:
                raise ValueError("scope=PART bo'lganda part_id majburiy.")
            part_result = await db.execute(
                select(ReadingPart).where(
                    ReadingPart.id == part_id,
                    ReadingPart.test_id == test_id,
                    ReadingPart.is_active == True,
                )
            )
            if not part_result.scalar_one_or_none():
                raise ValueError(
                    f"part_id={part_id} ushbu testga tegishli emas yoki faol emas."
                )

        # ── EXAM: takror urinishni taqiqlash ──────────────────────────
        if mode == AttemptModeEnum.EXAM:
            exam_filter = [
                UserTestAttempt.user_id == user_id,
                UserTestAttempt.test_id == test_id,
                UserTestAttempt.mode == AttemptModeEnum.EXAM,
            ]
            if scope == AttemptScopeEnum.PART:
                exam_filter.append(UserTestAttempt.part_id == part_id)

            existing_result = await db.execute(
                select(UserTestAttempt).where(*exam_filter)
            )
            existing = existing_result.scalar_one_or_none()
            if existing:
                if existing.is_completed:
                    raise ValueError(
                        "Siz bu testni allaqachon EXAM rejimida topshirgansiz. "
                        "Har bir test faqat bir marta topshirilishi mumkin."
                    )
                else:
                    raise ValueError(
                        f"Siz bu testni EXAM rejimida allaqachon boshlagansiz "
                        f"(attempt_id={existing.id}). "
                        f"Avval mavjud attemptni tugatib yuboring."
                    )

        attempt = UserTestAttempt(
            user_id=user_id,
            test_id=test_id,
            part_id=part_id if scope == AttemptScopeEnum.PART else None,
            mode=mode,
            scope=scope,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        )
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        return attempt

<<<<<<< HEAD
=======
    # ──────────────────────────────────────────────────────────────────
    # SUBMIT
    # ──────────────────────────────────────────────────────────────────

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    @staticmethod
    async def submit(
        db: AsyncSession,
        user_id: UUID,
<<<<<<< HEAD
        attempt_id: int,
        payload: SubmitAnswersIn,
    ) -> ReadingAttempt:
        result = await db.execute(
            select(ReadingAttempt).where(
                ReadingAttempt.id == attempt_id,
                ReadingAttempt.user_id == user_id,
            )
        )
        attempt = result.scalar_one_or_none()
        if not attempt:
            raise HTTPException(404, "Attempt not found")
        if attempt.is_completed:
            raise HTTPException(400, "Attempt already submitted")

        # Fetch all sub-questions in a single query
        sq_ids = [a.sub_question_id for a in payload.answers]
        sq_result = await db.execute(
            select(ReadingSubQuestion).where(ReadingSubQuestion.id.in_(sq_ids))
        )
        sq_map: Dict[int, ReadingSubQuestion] = {
            sq.id: sq for sq in sq_result.scalars().all()
        }

        # FIX #2: correct_questions — band_score uchun raw count (points hisobsiz).
        # weighted_correct — score_percent uchun points ni hisobga oladi.
        correct_questions = 0
        weighted_correct = 0
        incorrect = 0
        unanswered = 0
        total_points = 0
        now = _utcnow()
=======
        payload: SubmitAnswersIn,
    ) -> UserTestAttempt:
        """
        Barcha javoblarni baholaydi, band score hisoblaydi,
        attemptni yakunlaydi va AttemptAnalysis yaratadi.
        Attempt faqat bir marta topshirilishi mumkin.
        """
        result = await db.execute(
            select(UserTestAttempt).where(
                UserTestAttempt.id == payload.attempt_id,
                UserTestAttempt.user_id == user_id,
            )
        )
        attempt = result.scalar_one_or_none()

        if not attempt:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Attempt not found.")
        if attempt.is_completed:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                detail="This attempt has already been submitted.",
            )

        # Barcha sub-savollarni bir so'rovda ol
        sq_ids = [a.sub_question_id for a in payload.answers]
        sq_result = await db.execute(
            select(SubQuestion).where(SubQuestion.id.in_(sq_ids))
        )
        sq_map: Dict[int, SubQuestion] = {sq.id: sq for sq in sq_result.scalars().all()}

        correct = incorrect = 0
        answer_objects: List[UserQuestionAnswer] = []
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        for ans in payload.answers:
            sq = sq_map.get(ans.sub_question_id)
            if not sq:
                continue

<<<<<<< HEAD
            total_points += sq.points

            if not ans.given_answer:
                ans_status = AnswerStatusEnum.UNANSWERED
                unanswered += 1
            elif (
                sq.correct_answer
                and ans.given_answer.strip().lower()
                == sq.correct_answer.strip().lower()
            ):
                ans_status = AnswerStatusEnum.CORRECT
                correct_questions += 1  # raw count → band score
                weighted_correct += sq.points  # weighted → score_percent
=======
            given = (ans.given_answer or "").strip().lower()
            correct_a = (sq.correct_answer or "").strip().lower()

            if not given:
                ans_status = AnswerStatusEnum.UNANSWERED
            elif given == correct_a:
                ans_status = AnswerStatusEnum.CORRECT
                correct += 1
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            else:
                ans_status = AnswerStatusEnum.INCORRECT
                incorrect += 1

<<<<<<< HEAD
            db.add(
                ReadingUserAnswer(
                    attempt_id=attempt_id,
                    sub_question_id=ans.sub_question_id,
                    given_answer=ans.given_answer,
                    status=ans_status,
                    answered_at=now if ans.given_answer else None,
                )
            )

        total = correct_questions + incorrect + unanswered
        attempt.total_questions = total
        attempt.correct_count = correct_questions
        attempt.incorrect_count = incorrect
        attempt.unanswered_count = unanswered
        # score_percent: weighted points bilan hisoblanadi
        attempt.score_percent = (
            _accuracy(weighted_correct, total_points) if total_points else 0.0
        )
        attempt.band_score = _band(correct_questions)  # band uses raw count
        attempt.time_spent_sec = payload.time_spent_sec
        attempt.finished_at = now
        attempt.is_completed = True

        await db.commit()
        await db.refresh(attempt)

        # Generate analysis record
        await AnalysisService.create_analysis(db, attempt)
        return attempt

    @staticmethod
    async def get_result(
        db: AsyncSession, user_id: UUID, attempt_id: int
    ) -> AttemptResultOut:
        result = await db.execute(
            select(ReadingAttempt)
            .where(ReadingAttempt.id == attempt_id, ReadingAttempt.user_id == user_id)
            .options(selectinload(ReadingAttempt.question_answers))
        )
        attempt = result.scalar_one_or_none()
        if not attempt:
            raise HTTPException(404, "Attempt not found")

        # Resolve passage_number and question_type for each answer
        sq_ids = [ua.sub_question_id for ua in attempt.question_answers]
        if sq_ids:
            rows = await db.execute(
                select(
                    ReadingSubQuestion.id,
                    ReadingSubQuestion.question_number,
                    ReadingSubQuestion.correct_answer,
                    ReadingSubQuestion.points,
                    ReadingPassage.passage_number,
                    ReadingQuestionGroup.type.label("q_type"),
                )
                .join(
                    ReadingQuestionGroup,
                    ReadingSubQuestion.group_id == ReadingQuestionGroup.id,
                )
                .join(
                    ReadingPassage, ReadingQuestionGroup.passage_id == ReadingPassage.id
                )
                .where(ReadingSubQuestion.id.in_(sq_ids))
            )
            sq_info: Dict[int, dict] = {
                r.id: {
                    "question_number": r.question_number,
                    "correct_answer": r.correct_answer,
                    "points": r.points,
                    "passage_number": r.passage_number,
                    "q_type": r.q_type.value
                    if hasattr(r.q_type, "value")
                    else r.q_type,
                }
                for r in rows
            }
        else:
            sq_info = {}

        question_results: list[QuestionResultOut] = []
        passage_data: Dict[int, dict] = {}
        qtype_data: Dict[str, dict] = {}

        for ua in attempt.question_answers:
            info = sq_info.get(ua.sub_question_id, {})
            pn = info.get("passage_number", 0)
            qt = info.get("q_type", "UNKNOWN")
            question_results.append(
                QuestionResultOut(
                    sub_question_id=ua.sub_question_id,
                    question_number=info.get("question_number", 0),
                    given_answer=ua.given_answer,
                    correct_answer=info.get("correct_answer"),
                    status=ua.status,
                    points=info.get("points", 1),
                    passage_number=pn,
                )
            )

            # Passage stats accumulation
            if pn not in passage_data:
                passage_data[pn] = {
                    "passage_number": pn,
                    "title": "",
                    "correct": 0,
                    "incorrect": 0,
                    "unanswered": 0,
                    "total": 0,
                }
            passage_data[pn]["total"] += 1
            if ua.status == AnswerStatusEnum.CORRECT:
                passage_data[pn]["correct"] += 1
            elif ua.status == AnswerStatusEnum.INCORRECT:
                passage_data[pn]["incorrect"] += 1
            else:
                passage_data[pn]["unanswered"] += 1

            # FIX #5: question_type_stats to'g'ri hisoblanadi
            if qt not in qtype_data:
                qtype_data[qt] = {
                    "question_type": qt,
                    "correct": 0,
                    "incorrect": 0,
                    "unanswered": 0,
                    "total": 0,
                }
            qtype_data[qt]["total"] += 1
            if ua.status == AnswerStatusEnum.CORRECT:
                qtype_data[qt]["correct"] += 1
            elif ua.status == AnswerStatusEnum.INCORRECT:
                qtype_data[qt]["incorrect"] += 1
            else:
                qtype_data[qt]["unanswered"] += 1

        # Fetch passage titles
        if attempt.test_id:
            test_res = await db.execute(
                select(ReadingPassage).where(ReadingPassage.test_id == attempt.test_id)
            )
            passage_titles: Dict[int, str] = {
                p.passage_number: p.title for p in test_res.scalars().all()
            }
        else:
            passage_titles = {}

        for pn, d in passage_data.items():
            d["title"] = passage_titles.get(pn, f"Passage {pn}")

        passage_stats = [
            PassageStatOut(
                **d,
                accuracy_pct=_accuracy(d["correct"], d["total"]),
            )
            for d in passage_data.values()
        ]

        question_type_stats = [
            QuestionTypeStatOut(
                **d,
                accuracy_pct=_accuracy(d["correct"], d["total"]),
            )
            for d in qtype_data.values()
        ]

        return AttemptResultOut(
            attempt_id=attempt.id,
            test_id=attempt.test_id,
            mode=attempt.mode,
            scope=attempt.scope,
=======
            ua = UserQuestionAnswer(
                attempt_id=attempt.id,
                sub_question_id=sq.id,
                given_answer=ans.given_answer,
                status=ans_status,
                answered_at=_utcnow(),
            )
            db.add(ua)
            answer_objects.append(ua)

        total = len(payload.answers)
        unanswered = total - correct - incorrect
        now = _utcnow()

        attempt.is_completed = True
        attempt.finished_at = now
        attempt.total_questions = total
        attempt.correct_count = correct
        attempt.incorrect_count = incorrect
        attempt.unanswered_count = unanswered
        attempt.score_percent = round(correct / total * 100, 1) if total else 0.0
        attempt.band_score = _calculate_band(correct)

        if attempt.started_at:
            started = attempt.started_at
            if started.tzinfo is None:
                started = started.replace(tzinfo=timezone.utc)
            attempt.time_spent_sec = int((now - started).total_seconds())

        await db.flush()

        await AnalysisService.create_for_attempt(
            db=db,
            attempt=attempt,
            sq_map=sq_map,
            answer_statuses={
                ans.sub_question_id: ans.given_answer for ans in payload.answers
            },
        )

        await db.commit()

        # commit dan keyin eager load bilan qayta yukla
        refreshed = await db.execute(
            select(UserTestAttempt)
            .options(
                selectinload(UserTestAttempt.question_answers).selectinload(
                    UserQuestionAnswer.sub_question
                )
            )
            .where(UserTestAttempt.id == attempt.id)
        )
        return refreshed.scalar_one()

    # ──────────────────────────────────────────────────────────────────
    # GET RESULT  (role-aware)
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def get_result(
        db: AsyncSession,
        attempt_id: int,
        user_id: UUID,
        role: UserRoleEnum = UserRoleEnum.USER,
    ) -> AttemptResultOut:
        """
        Attempt to'liq natijasini qaytaradi.
        USER           — faqat o'z attemptini ko'ra oladi.
        ADMIN / TEACHER — istalgan attemptni ko'ra oladi.
        """
        is_privileged = role in (UserRoleEnum.ADMIN, UserRoleEnum.TEACHER)

        query = (
            select(UserTestAttempt)
            .options(
                selectinload(UserTestAttempt.question_answers).selectinload(
                    UserQuestionAnswer.sub_question
                )
            )
            .where(UserTestAttempt.id == attempt_id)
        )
        if not is_privileged:
            query = query.where(UserTestAttempt.user_id == user_id)

        result = await db.execute(query)
        attempt = result.scalar_one_or_none()

        if not attempt:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Result not found.")

        question_results: List[QuestionResultOut] = []
        for ua in attempt.question_answers:
            sq: SubQuestion = ua.sub_question
            question_results.append(
                QuestionResultOut(
                    sub_question_id=sq.id,
                    question_number=sq.question_number,
                    given_answer=ua.given_answer,
                    correct_answer=sq.correct_answer,
                    status=ua.status,
                    explanation=sq.explanation,
                    from_passage=sq.from_passage,
                )
            )

        return AttemptResultOut(
            attempt_id=attempt.id,
            test_id=attempt.test_id,
            user_id=attempt.user_id,
            mode=attempt.mode,
            scope=attempt.scope,
            part_id=attempt.part_id,
            started_at=attempt.started_at,
            finished_at=attempt.finished_at,
            is_completed=attempt.is_completed,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            total_questions=attempt.total_questions,
            correct_count=attempt.correct_count,
            incorrect_count=attempt.incorrect_count,
            unanswered_count=attempt.unanswered_count,
            score_percent=attempt.score_percent,
            band_score=attempt.band_score,
            time_spent_sec=attempt.time_spent_sec,
<<<<<<< HEAD
            started_at=attempt.started_at,
            finished_at=attempt.finished_at,
            question_results=question_results,
            passage_stats=passage_stats,
            question_type_stats=question_type_stats,
        )

    @staticmethod
    async def user_history(
        db: AsyncSession, user_id: UUID, skip: int, limit: int
    ) -> list[AttemptHistoryOut]:
        result = await db.execute(
            select(ReadingAttempt)
            .where(ReadingAttempt.user_id == user_id)
            .order_by(ReadingAttempt.started_at.desc())
            .offset(skip)
            .limit(limit)
            .options(selectinload(ReadingAttempt.test))
        )
        attempts = result.scalars().all()
=======
            question_results=sorted(question_results, key=lambda r: r.question_number),
        )

    # ──────────────────────────────────────────────────────────────────
    # HISTORY — current user
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def user_history(
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> List[AttemptHistoryOut]:
        """Foydalanuvchining o'z attempt tarixini qaytaradi, yangirog'i birinchi."""
        result = await db.execute(
            select(UserTestAttempt, ReadingTest.global_title)
            .join(ReadingTest, ReadingTest.id == UserTestAttempt.test_id)
            .where(UserTestAttempt.user_id == user_id)
            .order_by(UserTestAttempt.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return [
            AttemptHistoryOut(
                attempt_id=a.id,
                test_id=a.test_id,
<<<<<<< HEAD
                test_title=a.test.title if a.test else "",
                mode=a.mode,
                scope=a.scope,
                is_retake=a.is_retake,
                total_questions=a.total_questions,
                correct_count=a.correct_count,
                score_percent=a.score_percent,
                band_score=a.band_score,
                started_at=a.started_at,
                finished_at=a.finished_at,
                is_completed=a.is_completed,
            )
            for a in attempts
        ]

    @staticmethod
    # FIX #6: return type list[AttemptHistoryOut] ga o'zgartirildi (raw ORM emas)
    async def all_history(
        db: AsyncSession, skip: int, limit: int, user_id: Optional[UUID] = None
    ) -> list[AttemptHistoryOut]:
        q = select(ReadingAttempt).options(selectinload(ReadingAttempt.test))
        if user_id:
            q = q.where(ReadingAttempt.user_id == user_id)
        q = q.order_by(ReadingAttempt.started_at.desc()).offset(skip).limit(limit)
        result = await db.execute(q)
        attempts = result.scalars().all()
=======
                global_title=title,
                mode=a.mode,
                scope=a.scope,
                part_id=a.part_id,
                started_at=a.started_at,
                finished_at=a.finished_at,
                is_completed=a.is_completed,
                score_percent=a.score_percent,
                band_score=a.band_score,
                correct_count=a.correct_count,
                total_questions=a.total_questions,
            )
            for a, title in result.all()
        ]

    # ──────────────────────────────────────────────────────────────────
    # HISTORY — all users  (ADMIN / TEACHER)
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def all_history(
        db: AsyncSession,
        filter_user_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[AttemptHistoryOut]:
        """
        Barcha foydalanuvchilarning attempt tarixini qaytaradi.
        Access control: ADMIN yoki TEACHER (router da tekshiriladi).
        """
        query = (
            select(UserTestAttempt, ReadingTest.global_title)
            .join(ReadingTest, ReadingTest.id == UserTestAttempt.test_id)
            .order_by(UserTestAttempt.started_at.desc())
        )
        if filter_user_id is not None:
            query = query.where(UserTestAttempt.user_id == filter_user_id)

        result = await db.execute(query.offset(skip).limit(limit))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return [
            AttemptHistoryOut(
                attempt_id=a.id,
                test_id=a.test_id,
<<<<<<< HEAD
                test_title=a.test.title if a.test else "",
                mode=a.mode,
                scope=a.scope,
                is_retake=a.is_retake,
                total_questions=a.total_questions,
                correct_count=a.correct_count,
                score_percent=a.score_percent,
                band_score=a.band_score,
                started_at=a.started_at,
                finished_at=a.finished_at,
                is_completed=a.is_completed,
            )
            for a in attempts
=======
                global_title=title,
                mode=a.mode,
                scope=a.scope,
                part_id=a.part_id,
                started_at=a.started_at,
                finished_at=a.finished_at,
                is_completed=a.is_completed,
                score_percent=a.score_percent,
                band_score=a.band_score,
                correct_count=a.correct_count,
                total_questions=a.total_questions,
            )
            for a, title in result.all()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        ]


# ══════════════════════════════════════════════════════════════════════
<<<<<<< HEAD
=======
# AnalysisService
# ══════════════════════════════════════════════════════════════════════


class AnalysisService:
    # ──────────────────────────────────────────────────────────────────
    # CREATE  (submit dan avtomatik chaqiriladi)
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def create_for_attempt(
        db: AsyncSession,
        attempt: UserTestAttempt,
        sq_map: Dict[int, SubQuestion],
        answer_statuses: Dict[int, Optional[str]],  # sub_question_id → given_answer
    ) -> AttemptAnalysis:
        """
        Attempt topshirilgandan so'ng chaqiriladi.
        SubQuestion → QuestionGroup → ReadingPart zanjiri orqali
        har bir savol uchun to'liq tahlil yig'adi va AttemptAnalysis saqlaydi.
        """
        group_ids = {sq.group_id for sq in sq_map.values()}
        groups_result = await db.execute(
            select(QuestionGroup).where(QuestionGroup.id.in_(group_ids))
        )
        group_map: Dict[int, QuestionGroup] = {
            g.id: g for g in groups_result.scalars().all()
        }

        part_ids = {g.part_id for g in group_map.values()}
        parts_result = await db.execute(
            select(ReadingPart).where(ReadingPart.id.in_(part_ids))
        )
        part_map: Dict[int, ReadingPart] = {
            p.id: p for p in parts_result.scalars().all()
        }

        type_stats: Dict[str, Dict[str, int]] = defaultdict(
            lambda: {"correct": 0, "incorrect": 0, "unanswered": 0, "total": 0}
        )
        part_stats: Dict[str, Dict] = {}
        per_question_detail: List[dict] = []

        for sq_id, sq in sq_map.items():
            group = group_map.get(sq.group_id)
            if not group:
                continue
            part = part_map.get(group.part_id)
            if not part:
                continue

            given = answer_statuses.get(sq_id)
            given_clean = (given or "").strip().lower()
            correct_a = (sq.correct_answer or "").strip().lower()

            if not given_clean:
                q_status = AnswerStatusEnum.UNANSWERED
            elif given_clean == correct_a:
                q_status = AnswerStatusEnum.CORRECT
            else:
                q_status = AnswerStatusEnum.INCORRECT

            type_key = group.type.value
            part_key = str(part.part)

            type_stats[type_key]["total"] += 1
            type_stats[type_key][q_status.value.lower()] += 1

            if part_key not in part_stats:
                part_stats[part_key] = {
                    "title": part.title,
                    "correct": 0,
                    "incorrect": 0,
                    "unanswered": 0,
                    "total": 0,
                }
            part_stats[part_key]["total"] += 1
            part_stats[part_key][q_status.value.lower()] += 1

            per_question_detail.append(
                {
                    "question_number": sq.question_number,
                    "question_type": type_key,
                    "part": part.part,
                    "part_title": part.title,
                    "status": q_status.value,
                    "given_answer": given,
                    "correct_answer": sq.correct_answer,
                    "explanation": sq.explanation,
                    "from_passage": sq.from_passage,
                }
            )

        question_type_breakdown = {}
        weak_question_types = []

        for t_key, stats in type_stats.items():
            acc = _accuracy(stats["correct"], stats["total"])
            question_type_breakdown[t_key] = {
                "correct": stats["correct"],
                "incorrect": stats["incorrect"],
                "unanswered": stats["unanswered"],
                "total": stats["total"],
                "accuracy_pct": acc,
            }
            if acc < _WEAK_THRESHOLD:
                weak_question_types.append(t_key)

        part_breakdown = {}
        for p_key, stats in part_stats.items():
            part_breakdown[p_key] = {
                "title": stats["title"],
                "correct": stats["correct"],
                "incorrect": stats["incorrect"],
                "unanswered": stats["unanswered"],
                "total": stats["total"],
                "accuracy_pct": _accuracy(stats["correct"], stats["total"]),
            }

        avg_time = None
        if attempt.time_spent_sec and len(sq_map) > 0:
            avg_time = round(attempt.time_spent_sec / len(sq_map), 1)

        per_question_detail.sort(key=lambda x: x["question_number"])

        analysis = AttemptAnalysis(
            attempt_id=attempt.id,
            question_type_breakdown=question_type_breakdown,
            part_breakdown=part_breakdown,
            weak_question_types=weak_question_types,
            per_question_detail=per_question_detail,
            avg_time_per_question_sec=avg_time,
        )
        db.add(analysis)
        return analysis

    # ──────────────────────────────────────────────────────────────────
    # GET  (role-aware)
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    async def get_analysis(
        db: AsyncSession,
        attempt_id: int,
        user_id: UUID,
        role: UserRoleEnum = UserRoleEnum.USER,
    ) -> AttemptAnalysisOut:
        """
        Attempt tahlilini qaytaradi.
        USER — faqat o'z attemptini ko'ra oladi.
        ADMIN/TEACHER — istalgan attemptni ko'ra oladi.
        """
        is_privileged = role in (UserRoleEnum.ADMIN, UserRoleEnum.TEACHER)

        attempt_query = select(UserTestAttempt).where(UserTestAttempt.id == attempt_id)
        if not is_privileged:
            attempt_query = attempt_query.where(UserTestAttempt.user_id == user_id)
        attempt_result = await db.execute(attempt_query)
        attempt = attempt_result.scalar_one_or_none()

        if not attempt:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Attempt not found.")

        if not attempt.is_completed:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                detail="Attempt has not been submitted yet.",
            )

        analysis_result = await db.execute(
            select(AttemptAnalysis).where(AttemptAnalysis.attempt_id == attempt_id)
        )
        analysis = analysis_result.scalar_one_or_none()

        if not analysis:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                detail="Analysis not found for this attempt.",
            )

        return AttemptAnalysisOut(
            attempt_id=analysis.attempt_id,
            created_at=analysis.created_at,
            question_type_breakdown={
                k: QuestionTypeStatOut(**v)
                for k, v in analysis.question_type_breakdown.items()
            },
            part_breakdown={
                k: PartStatOut(**v) for k, v in analysis.part_breakdown.items()
            },
            weak_question_types=analysis.weak_question_types,
            per_question_detail=[
                PerQuestionDetailOut(**d) for d in analysis.per_question_detail
            ],
            avg_time_per_question_sec=analysis.avg_time_per_question_sec,
        )


# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
# ProgressService
# ══════════════════════════════════════════════════════════════════════


class ProgressService:
    @staticmethod
    async def get_progress(
<<<<<<< HEAD
        db: AsyncSession, user_id: UUID, test_id: str
    ) -> ProgressOut:
        test_res = await db.execute(
            select(ReadingTest).where(ReadingTest.id == test_id)
        )
        test = test_res.scalar_one_or_none()
        if not test:
            raise HTTPException(404, "Test not found")

        attempts_res = await db.execute(
            select(ReadingAttempt)
            .where(
                ReadingAttempt.user_id == user_id,
                ReadingAttempt.test_id == test_id,
                ReadingAttempt.is_completed == True,
            )
            .order_by(ReadingAttempt.finished_at.asc())
        )
        attempts = attempts_res.scalars().all()

        points = [
            ProgressPointOut(
                date=a.finished_at.strftime("%Y-%m-%d") if a.finished_at else "",
                band_score=a.band_score or 0.0,
                correct_count=a.correct_count,
                total_questions=a.total_questions,
            )
            for a in attempts
        ]
        return ProgressOut(test_id=test_id, test_title=test.title, attempts=points)


# ══════════════════════════════════════════════════════════════════════
# AnalysisService
# ══════════════════════════════════════════════════════════════════════


class AnalysisService:
    @staticmethod
    async def create_analysis(
        db: AsyncSession, attempt: ReadingAttempt
    ) -> ReadingAttemptAnalysis:
        """Submit dan keyin avtomatik chaqiriladi."""
        ua_res = await db.execute(
            select(ReadingUserAnswer)
            .where(ReadingUserAnswer.attempt_id == attempt.id)
            .options(selectinload(ReadingUserAnswer.sub_question))
        )
        user_answers = ua_res.scalars().all()

        # Fetch question groups to determine question_type
        sq_ids = [ua.sub_question_id for ua in user_answers]
        if sq_ids:
            rows = await db.execute(
                select(
                    ReadingSubQuestion.id,
                    ReadingQuestionGroup.type.label("q_type"),
                    ReadingPassage.passage_number,
                    ReadingPassage.title.label("p_title"),
                )
                .join(
                    ReadingQuestionGroup,
                    ReadingSubQuestion.group_id == ReadingQuestionGroup.id,
                )
                .join(
                    ReadingPassage, ReadingQuestionGroup.passage_id == ReadingPassage.id
                )
                .where(ReadingSubQuestion.id.in_(sq_ids))
            )
            meta: Dict[int, dict] = {
                r.id: {
                    "q_type": r.q_type,
                    "passage_number": r.passage_number,
                    "p_title": r.p_title,
                }
                for r in rows
            }
        else:
            meta = {}

        qt_breakdown: Dict[str, dict] = defaultdict(
            lambda: {"correct": 0, "incorrect": 0, "unanswered": 0, "total": 0}
        )
        p_breakdown: Dict[str, dict] = defaultdict(
            lambda: {
                "correct": 0,
                "incorrect": 0,
                "unanswered": 0,
                "total": 0,
                "title": "",
            }
        )
        per_q_detail: list = []

        for ua in user_answers:
            m = meta.get(ua.sub_question_id, {})
            qt = m.get("q_type", "UNKNOWN")
            if hasattr(qt, "value"):
                qt = qt.value
            pn_key = str(m.get("passage_number", "0"))

            qt_breakdown[qt]["total"] += 1
            p_breakdown[pn_key]["total"] += 1
            p_breakdown[pn_key]["title"] = m.get("p_title", "")

            if ua.status == AnswerStatusEnum.CORRECT:
                qt_breakdown[qt]["correct"] += 1
                p_breakdown[pn_key]["correct"] += 1
            elif ua.status == AnswerStatusEnum.INCORRECT:
                qt_breakdown[qt]["incorrect"] += 1
                p_breakdown[pn_key]["incorrect"] += 1
            else:
                qt_breakdown[qt]["unanswered"] += 1
                p_breakdown[pn_key]["unanswered"] += 1

            sq = ua.sub_question
            per_q_detail.append(
                {
                    "sub_question_id": ua.sub_question_id,
                    "question_number": sq.question_number if sq else None,
                    "question_type": qt,
                    "passage_number": m.get("passage_number"),
                    "given_answer": ua.given_answer,
                    "correct_answer": sq.correct_answer if sq else None,
                    "status": ua.status.value,
                }
            )

        # Compute accuracy percentage
        for d in qt_breakdown.values():
            d["accuracy_pct"] = _accuracy(d["correct"], d["total"])
        for d in p_breakdown.values():
            d["accuracy_pct"] = _accuracy(d["correct"], d["total"])

        weak_qt = [
            qt
            for qt, d in qt_breakdown.items()
            if d["total"] > 0 and d["accuracy_pct"] < _WEAK_THRESHOLD
        ]

        avg_time = (
            round(attempt.time_spent_sec / attempt.total_questions, 1)
            if attempt.time_spent_sec and attempt.total_questions
            else None
        )

        analysis = ReadingAttemptAnalysis(
            attempt_id=attempt.id,
            question_type_breakdown=dict(qt_breakdown),
            passage_breakdown=dict(p_breakdown),
            weak_question_types=weak_qt,
            per_question_detail=per_q_detail,
            avg_time_per_question_sec=avg_time,
        )
        db.add(analysis)
        await db.commit()
        await db.refresh(analysis)
        return analysis

    @staticmethod
    async def get_analysis(
        db: AsyncSession, user_id: UUID, attempt_id: int
    ) -> AttemptAnalysisOut:
        result = await db.execute(
            select(ReadingAttemptAnalysis)
            .join(
                ReadingAttempt, ReadingAttemptAnalysis.attempt_id == ReadingAttempt.id
            )
            .where(
                ReadingAttemptAnalysis.attempt_id == attempt_id,
                ReadingAttempt.user_id == user_id,
            )
        )
        analysis = result.scalar_one_or_none()
        if not analysis:
            raise HTTPException(404, "Analysis not found")
        return AttemptAnalysisOut(
            attempt_id=analysis.attempt_id,
            question_type_breakdown=analysis.question_type_breakdown,
            passage_breakdown=analysis.passage_breakdown,
            weak_question_types=analysis.weak_question_types,
            per_question_detail=analysis.per_question_detail,
            avg_time_per_question_sec=analysis.avg_time_per_question_sec,
            created_at=analysis.created_at,
        )

    @staticmethod
    async def admin_get_analysis(
        db: AsyncSession, attempt_id: int
    ) -> AttemptAnalysisOut:
        result = await db.execute(
            select(ReadingAttemptAnalysis).where(
                ReadingAttemptAnalysis.attempt_id == attempt_id
            )
        )
        analysis = result.scalar_one_or_none()
        if not analysis:
            raise HTTPException(404, "Analysis not found")
        return AttemptAnalysisOut(
            attempt_id=analysis.attempt_id,
            question_type_breakdown=analysis.question_type_breakdown,
            passage_breakdown=analysis.passage_breakdown,
            weak_question_types=analysis.weak_question_types,
            per_question_detail=analysis.per_question_detail,
            avg_time_per_question_sec=analysis.avg_time_per_question_sec,
            created_at=analysis.created_at,
=======
        db: AsyncSession,
        user_id: UUID,
    ) -> ProgressOut:
        """
        Foydalanuvchining barcha tugallangan attemptlari bo'yicha
        umumiy progress tahlilini qaytaradi.
        PRACTICE va EXAM, FULL va PART attemptlari birgalikda hisoblanadi.
        """
        attempts_result = await db.execute(
            select(UserTestAttempt, ReadingTest.global_title)
            .join(ReadingTest, ReadingTest.id == UserTestAttempt.test_id)
            .where(
                UserTestAttempt.user_id == user_id,
                UserTestAttempt.is_completed == True,  # noqa: E712
                UserTestAttempt.band_score.isnot(None),
            )
            .order_by(UserTestAttempt.finished_at.asc())
        )
        rows = attempts_result.all()

        if not rows:
            return ProgressOut(
                total_attempts=0,
                band_trend=[],
                overall_type_accuracy={},
                top_weak_types=[],
                type_trends=[],
            )

        attempt_ids = [a.id for a, _ in rows]

        analyses_result = await db.execute(
            select(AttemptAnalysis).where(AttemptAnalysis.attempt_id.in_(attempt_ids))
        )
        analysis_map: Dict[int, AttemptAnalysis] = {
            an.attempt_id: an for an in analyses_result.scalars().all()
        }

        band_trend: List[ProgressPointOut] = []
        band_scores: List[float] = []

        for attempt, title in rows:
            if attempt.band_score is not None:
                band_scores.append(attempt.band_score)
                band_trend.append(
                    ProgressPointOut(
                        attempt_id=attempt.id,
                        test_id=attempt.test_id,
                        global_title=title,
                        mode=attempt.mode,
                        scope=attempt.scope,
                        finished_at=attempt.finished_at,
                        band_score=attempt.band_score,
                        score_percent=attempt.score_percent,
                        correct_count=attempt.correct_count,
                        total_questions=attempt.total_questions,
                        time_spent_sec=attempt.time_spent_sec,
                    )
                )

        cumulative_type: Dict[str, Dict[str, int]] = defaultdict(
            lambda: {"correct": 0, "total": 0}
        )
        type_trend_data: Dict[str, List[dict]] = defaultdict(list)

        for attempt, _ in rows:
            analysis = analysis_map.get(attempt.id)
            if not analysis:
                continue

            finished_str = (
                attempt.finished_at.isoformat() if attempt.finished_at else None
            )

            for t_key, stats in analysis.question_type_breakdown.items():
                cumulative_type[t_key]["correct"] += stats["correct"]
                cumulative_type[t_key]["total"] += stats["total"]

                if finished_str:
                    type_trend_data[t_key].append(
                        {
                            "finished_at": finished_str,
                            "accuracy_pct": stats["accuracy_pct"],
                            "attempt_id": attempt.id,
                        }
                    )

        overall_type_accuracy: Dict[str, float] = {
            t_key: _accuracy(vals["correct"], vals["total"])
            for t_key, vals in cumulative_type.items()
        }

        top_weak_types = sorted(
            [t for t, acc in overall_type_accuracy.items() if acc < _WEAK_THRESHOLD],
            key=lambda t: overall_type_accuracy[t],
        )[:3]

        type_trends = [
            WeakTypeProgressOut(question_type=t_key, trend=trend_list)
            for t_key, trend_list in type_trend_data.items()
        ]

        return ProgressOut(
            total_attempts=len(rows),
            best_band_score=max(band_scores) if band_scores else None,
            latest_band_score=band_scores[-1] if band_scores else None,
            avg_band_score=round(sum(band_scores) / len(band_scores), 2)
            if band_scores
            else None,
            band_trend=band_trend,
            overall_type_accuracy=overall_type_accuracy,
            top_weak_types=top_weak_types,
            type_trends=type_trends,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        )
