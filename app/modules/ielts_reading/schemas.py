<<<<<<< HEAD
# app/modules/ielts_reading/schemas.py
=======
# app/modules/ielts/reading/schemas.py
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

<<<<<<< HEAD
from pydantic import BaseModel, Field, model_validator
=======
from pydantic import BaseModel, field_validator
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from .models import (
    AnswerStatusEnum,
    AttemptModeEnum,
    AttemptScopeEnum,
    DifficultyEnum,
    QuestionTypeEnum,
<<<<<<< HEAD
=======
    SubscriptionTierEnum,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)


# ══════════════════════════════════════════════════════════════════════
<<<<<<< HEAD
# Option
# ══════════════════════════════════════════════════════════════════════


class OptionCreate(BaseModel):
    option_key: str
    option_text: str
    order_index: int = 0
    is_correct: bool = False
    explanation: Optional[str] = None


class OptionOut(BaseModel):
    id: int
    option_key: str
    option_text: str
    order_index: int
=======
# Option schemas
# ══════════════════════════════════════════════════════════════════════


class OptionBase(BaseModel):
    option_key: str
    option_text: str
    order_index: int = 0


class OptionCreate(OptionBase):
    is_correct: bool = False
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


class OptionOut(OptionBase):
    """Sent to users — correct answer is hidden."""

    id: int

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    model_config = {"from_attributes": True}


class OptionWithAnswerOut(OptionOut):
<<<<<<< HEAD
    is_correct: bool
    explanation: Optional[str] = None


# ══════════════════════════════════════════════════════════════════════
# SubQuestion
# ══════════════════════════════════════════════════════════════════════


class SubQuestionCreate(BaseModel):
    question_number: int
    question_text: Optional[str] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    points: int = 1


class SubQuestionOut(BaseModel):
    id: int
    question_number: int
    question_text: Optional[str] = None
    points: int
=======
    """Sent to admin / result screen — includes correct flag and explanation."""

    is_correct: bool
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


# ══════════════════════════════════════════════════════════════════════
# SubQuestion schemas
# ══════════════════════════════════════════════════════════════════════


class SubQuestionBase(BaseModel):
    question_number: int
    question_text: Optional[str] = None
    points: int = 1


class SubQuestionCreate(SubQuestionBase):
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


class SubQuestionOut(SubQuestionBase):
    """Sent to users — correct answer is hidden."""

    id: int

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    model_config = {"from_attributes": True}


class SubQuestionWithAnswerOut(SubQuestionOut):
<<<<<<< HEAD
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None


# ══════════════════════════════════════════════════════════════════════
# QuestionGroup
# ══════════════════════════════════════════════════════════════════════


class QuestionGroupCreate(BaseModel):
    question_number: int
    type: QuestionTypeEnum
    question_text: Optional[str] = None
    instruction: Optional[str] = None
    context: Optional[str] = None
    image_url: Optional[str] = None
    diagram_data: Optional[str] = None
    table_data: Optional[Any] = None
    points: int = 1
=======
    """Sent to admin / result screen — includes correct answer."""

    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


# ══════════════════════════════════════════════════════════════════════
# QuestionGroup schemas
# ══════════════════════════════════════════════════════════════════════


class QuestionGroupBase(BaseModel):
    question_number: int
    type: QuestionTypeEnum
    instruction: Optional[str] = None
    question_text: Optional[str] = None
    context: Optional[str] = None
    heading_options: Optional[Any] = None
    table_data: Optional[Any] = None
    points: int = 1
    is_active: bool = True


class QuestionGroupCreate(QuestionGroupBase):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    sub_questions: List[SubQuestionCreate] = []
    options: List[OptionCreate] = []


<<<<<<< HEAD
class QuestionGroupOut(BaseModel):
    id: int
    question_number: int
    type: QuestionTypeEnum
    question_text: Optional[str] = None
    instruction: Optional[str] = None
    context: Optional[str] = None
    image_url: Optional[str] = None
    diagram_data: Optional[str] = None
    table_data: Optional[Any] = None
    sub_questions: List[SubQuestionOut] = []
    options: List[OptionOut] = []
    model_config = {"from_attributes": True}


class QuestionGroupWithAnswerOut(QuestionGroupOut):
    sub_questions: List[SubQuestionWithAnswerOut] = []
    options: List[OptionWithAnswerOut] = []


# ══════════════════════════════════════════════════════════════════════
# Passage
# ══════════════════════════════════════════════════════════════════════


class PassageCreate(BaseModel):
    passage_number: int = Field(..., ge=1, le=3)
    title: str
    content: str  # HTML yoki plain text
    image_url: Optional[str] = None
    word_count: Optional[int] = None
    question_groups: List[QuestionGroupCreate] = []


class PassageOut(BaseModel):
    id: int
    passage_number: int
    title: str
    content: str
    image_url: Optional[str] = None
    word_count: Optional[int] = None
    question_groups: List[QuestionGroupOut] = []
    model_config = {"from_attributes": True}


class PassageWithAnswerOut(PassageOut):
    question_groups: List[QuestionGroupWithAnswerOut] = []


# ══════════════════════════════════════════════════════════════════════
# ReadingTest
# ══════════════════════════════════════════════════════════════════════


class ReadingTestCreate(BaseModel):
    title: str
    difficulty: DifficultyEnum = DifficultyEnum.MEDIUM
    is_active: bool = True
    is_free: bool = False
    total_questions: int = 40
    time_limit_min: int = 60
    question_types: List[QuestionTypeEnum] = []
    passages: List[PassageCreate] = []


# FIX #7: _remap_orm — umumiy helper funksiya.
# ReadingTestListOut va ReadingTestOut har ikkalasi shu funksiyadan foydalanadi,
# lekin har biri o'ziga kerakli maydonlarni belgilaydi.
# Bu Pydantic v2 da parent/child validator chaqirilish tartibidagi
# noaniqlikni bartaraf etadi.


def _orm_to_test_dict(v: Any, include_passages: bool = False) -> dict:
    """ORM ReadingTest obyektini dict ga aylantiradi."""
    data: dict = {
        "id": v.id,
        "global_title": v.title,
        "is_active": v.is_active,
        "is_free": v.is_free,
        "parts_count": len(v.passages) if hasattr(v, "passages") and v.passages else 0,
        "total_questions": v.total_questions,
        "time_limit_min": v.time_limit_min,
        "question_types": v.question_types or [],
        "created_at": v.created_at,
    }
    if include_passages:
        data["passages"] = v.passages if hasattr(v, "passages") and v.passages else []
    return data


class ReadingTestListOut(BaseModel):
    id: str
    global_title: str
    is_active: bool
    is_free: bool
    parts_count: int = 0
    total_questions: int
    time_limit_min: int
    question_types: List[str] = []
    created_at: datetime

    model_config = {"from_attributes": True, "populate_by_name": True}

    @model_validator(mode="before")
    @classmethod
    def _remap(cls, v: Any) -> Any:
        if hasattr(v, "title"):
            return _orm_to_test_dict(v, include_passages=False)
        return v


class ReadingTestOut(ReadingTestListOut):
    passages: List[PassageOut] = []

    # FIX #7: parent _remap ni override qilish o'rniga yangi validator —
    # passages maydonini qo'shib to'liq dict qaytaradi.
    @model_validator(mode="before")
    @classmethod
    def _remap(cls, v: Any) -> Any:
        if hasattr(v, "title"):
            return _orm_to_test_dict(v, include_passages=True)
        return v


class ReadingTestWithAnswersOut(ReadingTestOut):
    passages: List[PassageWithAnswerOut] = []


# ══════════════════════════════════════════════════════════════════════
# JSON import (tashqi API formatidan)
# ══════════════════════════════════════════════════════════════════════


class _JsonOption(BaseModel):
    optionKey: str
    optionText: str
    orderIndex: int = 0
    isCorrect: bool = False
    model_config = {"extra": "allow"}


class _JsonSubQ(BaseModel):
    questionNumber: int
    questionText: Optional[str] = None
    correctAnswer: Optional[str] = None
    explanation: Optional[str] = None
    points: int = 1
    model_config = {"extra": "allow"}


class _JsonGroup(BaseModel):
    questionNumber: int
    type: Optional[str] = None
    questionText: Optional[str] = None
    instruction: Optional[str] = None
    context: Optional[str] = None
    imageUrl: Optional[str] = None
    diagramData: Optional[Any] = None
    tableData: Optional[Any] = None
    points: int = 1
    questions: Optional[List[_JsonSubQ]] = []
    options: Optional[List[_JsonOption]] = []
    model_config = {"extra": "allow"}


class _JsonPassage(BaseModel):
    id: Optional[int] = None
    passageNumber: int
    title: str
    content: str
    imageUrl: Optional[str] = None
    wordCount: Optional[int] = None
    questions: Optional[List[_JsonGroup]] = []
    model_config = {"extra": "allow"}


class JsonTestImport(BaseModel):
    """
    Tashqi API dan kelgan to'liq JSON.
    { id, title, difficulty, totalQuestions, timeLimitMin, passage1…passage3 }
    """

    id: Optional[int] = None
    title: str
    difficulty: Optional[str] = "MEDIUM"
    totalQuestions: Optional[int] = 40
    timeLimitMin: Optional[int] = 60
    is_free: Optional[bool] = False
    passage1: Optional[_JsonPassage] = None
    passage2: Optional[_JsonPassage] = None
    passage3: Optional[_JsonPassage] = None
    model_config = {"extra": "allow"}


# ══════════════════════════════════════════════════════════════════════
# Correct-answer patch
# ══════════════════════════════════════════════════════════════════════


class SetAnswerIn(BaseModel):
    correct_answer: str
    explanation: Optional[str] = None


class SetOptionCorrectIn(BaseModel):
    is_correct: bool


# ══════════════════════════════════════════════════════════════════════
# Attempt
# ══════════════════════════════════════════════════════════════════════


class StartAttemptIn(BaseModel):
    mode: AttemptModeEnum = AttemptModeEnum.PRACTICE
    scope: AttemptScopeEnum = AttemptScopeEnum.FULL
    passage_id: Optional[int] = None  # PART scope da majburiy


class StartAttemptOut(BaseModel):
    attempt_id: int
    test_id: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    is_retake: bool
    started_at: datetime
    model_config = {"from_attributes": True}

    @model_validator(mode="before")
    @classmethod
    def _remap(cls, v: Any) -> Any:
        if hasattr(v, "id") and not isinstance(v, dict):
            return {
                "attempt_id": v.id,
                "test_id": v.test_id,
                "mode": v.mode,
                "scope": v.scope,
                "is_retake": v.is_retake,
                "started_at": v.started_at,
            }
        return v


class AnswerIn(BaseModel):
=======
class QuestionGroupOut(QuestionGroupBase):
    """Sent to users."""

    id: int
    sub_questions: List[SubQuestionOut] = []
    options: List[OptionOut] = []

    model_config = {"from_attributes": True}


class QuestionGroupWithAnswersOut(QuestionGroupBase):
    """Sent to admin / result screen."""

    id: int
    sub_questions: List[SubQuestionWithAnswerOut] = []
    options: List[OptionWithAnswerOut] = []

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# ReadingPart schemas
# ══════════════════════════════════════════════════════════════════════


class ReadingPartBase(BaseModel):
    part: int
    title: str
    content: str
    time_limit_minutes: int = 20
    difficulty: DifficultyEnum = DifficultyEnum.MEDIUM
    is_active: bool = True
    total_questions: int = 0


class ReadingPartCreate(ReadingPartBase):
    question_groups: List[QuestionGroupCreate] = []


class ReadingPartOut(ReadingPartBase):
    """Sent to users."""

    id: int
    question_groups: List[QuestionGroupOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ReadingPartWithAnswersOut(ReadingPartBase):
    """Sent to admin / result screen."""

    id: int
    question_groups: List[QuestionGroupWithAnswersOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# ReadingTest schemas
# ══════════════════════════════════════════════════════════════════════


class ReadingTestBase(BaseModel):
    global_title: str
    is_active: bool = True
    is_free: bool = False
    # Testdagi asosiy question type lari (filtrlash uchun meta)
    question_types: List[QuestionTypeEnum] = []


class ReadingTestCreate(ReadingTestBase):
    parts: List[ReadingPartCreate] = []


class ReadingTestOut(ReadingTestBase):
    """Sent to users — passage + questions, no correct answers."""

    id: str
    parts: List[ReadingPartOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ReadingTestListOut(ReadingTestBase):
    """Lightweight schema for list endpoints — no passage content."""

    id: str
    created_at: datetime
    parts_count: int = 0

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# Attempt schemas
# ══════════════════════════════════════════════════════════════════════


class AnswerIn(BaseModel):
    """Single question answer submitted by the user."""

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    sub_question_id: int
    given_answer: Optional[str] = None


<<<<<<< HEAD
class SubmitAnswersIn(BaseModel):
    answers: List[AnswerIn]
    time_spent_sec: Optional[int] = None


# ══════════════════════════════════════════════════════════════════════
# Result
# ══════════════════════════════════════════════════════════════════════


class QuestionResultOut(BaseModel):
    sub_question_id: int
    question_number: int
    given_answer: Optional[str]
    correct_answer: Optional[str]
    status: AnswerStatusEnum
    points: int
    passage_number: int
    model_config = {"from_attributes": True}


class PassageStatOut(BaseModel):
    passage_number: int
    title: str
    correct: int
    incorrect: int
    unanswered: int
    total: int
    accuracy_pct: float


class QuestionTypeStatOut(BaseModel):
    question_type: str
    correct: int
    incorrect: int
    unanswered: int
    total: int
    accuracy_pct: float


class AttemptResultOut(BaseModel):
    attempt_id: int
    test_id: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
=======
class StartAttemptIn(BaseModel):
    test_id: str
    # PRACTICE (default) — cheksiz urinish, javoblar darhol ko'rinadi (FREE+)
    # EXAM               — faqat 1 marta, haqiqiy IELTS sharoiti  (PRO only)
    mode: AttemptModeEnum = AttemptModeEnum.PRACTICE
    # FULL (default) — butun test (barcha darajalar)
    # PART           — bitta passage  (PREMIUM / PRO only)
    scope: AttemptScopeEnum = AttemptScopeEnum.FULL
    # scope=PART da majburiy: qaysi part
    part_id: Optional[int] = None

    @field_validator("part_id")
    @classmethod
    def part_id_required_for_part_scope(
        cls, v: Optional[int], info: Any
    ) -> Optional[int]:
        scope = info.data.get("scope")
        if scope == AttemptScopeEnum.PART and v is None:
            raise ValueError("part_id is required when scope is PART.")
        return v


class StartAttemptOut(BaseModel):
    attempt_id: int
    started_at: datetime
    test_id: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    part_id: Optional[int] = None

    model_config = {"from_attributes": True}


class SubmitAnswersIn(BaseModel):
    attempt_id: int
    answers: List[AnswerIn]

    @field_validator("answers")
    @classmethod
    def answers_not_empty(cls, v: list) -> list:
        if not v:
            raise ValueError("At least one answer must be provided.")
        return v


class QuestionResultOut(BaseModel):
    """Per-question breakdown returned in the result."""

    sub_question_id: int
    question_number: int
    given_answer: Optional[str] = None
    correct_answer: Optional[str] = None
    status: AnswerStatusEnum
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


class AttemptResultOut(BaseModel):
    """Full graded result for a completed attempt."""

    attempt_id: int
    test_id: str
    user_id: UUID
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    part_id: Optional[int] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    is_completed: bool
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    total_questions: int
    correct_count: int
    incorrect_count: int
    unanswered_count: int
    score_percent: float
<<<<<<< HEAD
    band_score: Optional[float]
    time_spent_sec: Optional[int]
    started_at: datetime
    finished_at: Optional[datetime]
    question_results: List[QuestionResultOut] = []
    passage_stats: List[PassageStatOut] = []
    question_type_stats: List[QuestionTypeStatOut] = []
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# Analysis
# ══════════════════════════════════════════════════════════════════════


class AttemptAnalysisOut(BaseModel):
    attempt_id: int
    question_type_breakdown: Dict[str, Any]
    passage_breakdown: Dict[str, Any]
    weak_question_types: List[str]
    per_question_detail: List[Any]
    avg_time_per_question_sec: Optional[float]
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# History / Progress
# ══════════════════════════════════════════════════════════════════════


class AttemptHistoryOut(BaseModel):
    attempt_id: int
    test_id: str
    test_title: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    is_retake: bool
    total_questions: int
    correct_count: int
    score_percent: float
    band_score: Optional[float]
    started_at: datetime
    finished_at: Optional[datetime]
    is_completed: bool
    model_config = {"from_attributes": True}


class ProgressPointOut(BaseModel):
    date: str
    band_score: float
    correct_count: int
    total_questions: int


class ProgressOut(BaseModel):
    test_id: str
    test_title: str
    attempts: List[ProgressPointOut]


# ══════════════════════════════════════════════════════════════════════
# Generic
=======
    band_score: Optional[float] = None
    time_spent_sec: Optional[int] = None
    question_results: List[QuestionResultOut] = []

    model_config = {"from_attributes": True}


class AttemptHistoryOut(BaseModel):
    """Single entry in a user's attempt history list."""

    attempt_id: int
    test_id: str
    global_title: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    part_id: Optional[int] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    is_completed: bool
    score_percent: float
    band_score: Optional[float] = None
    correct_count: int
    total_questions: int

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# Analysis schemas
# ══════════════════════════════════════════════════════════════════════


class QuestionTypeStatOut(BaseModel):
    """Bitta question type uchun statistika."""

    correct: int
    incorrect: int
    unanswered: int
    total: int
    accuracy_pct: float


class PartStatOut(BaseModel):
    """Bitta passage (part) uchun statistika."""

    title: str
    correct: int
    incorrect: int
    unanswered: int
    total: int
    accuracy_pct: float


class PerQuestionDetailOut(BaseModel):
    """Har bir savol uchun batafsil tahlil."""

    question_number: int
    question_type: str
    part: int
    part_title: str
    status: AnswerStatusEnum
    given_answer: Optional[str] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    from_passage: Optional[str] = None


class AttemptAnalysisOut(BaseModel):
    """
    Attempt tahlili — submit qilinganda avtomatik yaratiladi.
    GET /attempts/{attempt_id}/analysis orqali qaytariladi.
    """

    attempt_id: int
    created_at: datetime

    question_type_breakdown: Dict[str, QuestionTypeStatOut]
    part_breakdown: Dict[str, PartStatOut]
    weak_question_types: List[str]
    per_question_detail: List[PerQuestionDetailOut]
    avg_time_per_question_sec: Optional[float] = None

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# Progress schemas
# ══════════════════════════════════════════════════════════════════════


class ProgressPointOut(BaseModel):
    """Bitta attempt uchun progress nuqtasi (grafik uchun)."""

    attempt_id: int
    test_id: str
    global_title: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    finished_at: datetime
    band_score: float
    score_percent: float
    correct_count: int
    total_questions: int
    time_spent_sec: Optional[int] = None


class WeakTypeProgressOut(BaseModel):
    """Vaqt o'tishi bilan question type accuracy o'zgarishi."""

    question_type: str
    trend: List[Dict[str, Any]]


class ProgressOut(BaseModel):
    """
    Foydalanuvchining umumiy progress tahlili.
    GET /attempts/progress orqali qaytariladi.
    """

    total_attempts: int
    best_band_score: Optional[float] = None
    latest_band_score: Optional[float] = None
    avg_band_score: Optional[float] = None

    band_trend: List[ProgressPointOut]
    overall_type_accuracy: Dict[str, float]
    top_weak_types: List[str]
    type_trends: List[WeakTypeProgressOut]


# ══════════════════════════════════════════════════════════════════════
# Generic response wrapper
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
# ══════════════════════════════════════════════════════════════════════


class SuccessResponse(BaseModel):
    success: bool = True
<<<<<<< HEAD
    message: str
=======
    message: str = "OK"
    data: Optional[Any] = None
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
