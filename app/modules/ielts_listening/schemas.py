# app/modules/ielts_listening/schemas.py

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from .models import (
    AnswerStatusEnum,
    AttemptModeEnum,
    AttemptScopeEnum,
    DifficultyEnum,
    QuestionTypeEnum,
)


# ══════════════════════════════════════════════════════════════════════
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
    model_config = {"from_attributes": True}


class OptionWithAnswerOut(OptionOut):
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
    model_config = {"from_attributes": True}


class SubQuestionWithAnswerOut(SubQuestionOut):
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
    sub_questions: List[SubQuestionCreate] = []
    options: List[OptionCreate] = []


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
    points: int
    sub_questions: List[SubQuestionOut] = []
    options: List[OptionOut] = []
    model_config = {"from_attributes": True}


class QuestionGroupWithAnswersOut(QuestionGroupOut):
    sub_questions: List[SubQuestionWithAnswerOut] = []
    options: List[OptionWithAnswerOut] = []


# ══════════════════════════════════════════════════════════════════════
# Section
# ══════════════════════════════════════════════════════════════════════


class SectionCreate(BaseModel):
    section_number: int = Field(..., ge=1, le=4)
    title: str
    question_groups: List[QuestionGroupCreate] = []


class SectionOut(BaseModel):
    id: int
    section_number: int
    title: str
    total_questions: int
    question_groups: List[QuestionGroupOut] = []
    model_config = {"from_attributes": True}


class SectionWithAnswersOut(SectionOut):
    question_groups: List[QuestionGroupWithAnswersOut] = []


# ══════════════════════════════════════════════════════════════════════
# ListeningTest
# ══════════════════════════════════════════════════════════════════════


class ListeningTestCreate(BaseModel):
    title: str
    audio_url: Optional[str] = None
    audio_duration_seconds: Optional[int] = None
    difficulty: DifficultyEnum = DifficultyEnum.MEDIUM
    is_active: bool = True
    is_free: bool = False
    question_types: List[QuestionTypeEnum] = []
    sections: List[SectionCreate] = []


class ListeningTestListOut(BaseModel):
    id: str
    title: str
    audio_url: Optional[str] = None
    audio_duration_seconds: Optional[int] = None
    difficulty: DifficultyEnum
    total_questions: int
    is_free: bool
    question_types: Optional[List[str]] = []
    created_at: datetime
    model_config = {"from_attributes": True}


class ListeningTestOut(BaseModel):
    id: str
    title: str
    audio_url: Optional[str] = None
    audio_duration_seconds: Optional[int] = None
    difficulty: DifficultyEnum
    total_questions: int
    is_free: bool
    question_types: Optional[List[str]] = []
    sections: List[SectionOut] = []
    created_at: datetime
    model_config = {"from_attributes": True}


class ListeningTestWithAnswersOut(ListeningTestOut):
    """Admin view — includes correct answers."""
    sections: List[SectionWithAnswersOut] = []


# ══════════════════════════════════════════════════════════════════════
# JSON Import  (tashqi API strukturasidan import)
# ══════════════════════════════════════════════════════════════════════


class _JsonSubQ(BaseModel):
    id: Optional[int] = None
    questionNumber: int
    type: Optional[str] = None
    questionText: Optional[str] = None
    points: int = 1
    options: Optional[List[Any]] = []
    model_config = {"extra": "allow"}


class _JsonOption(BaseModel):
    id: Optional[int] = None
    optionKey: str
    optionText: str
    orderIndex: int = 0
    model_config = {"extra": "allow"}


class _JsonGroup(BaseModel):
    id: Optional[int] = None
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


class _JsonSection(BaseModel):
    id: Optional[int] = None
    section: int
    title: str
    questions: Optional[List[_JsonGroup]] = []
    model_config = {"extra": "allow"}


class JsonTestImport(BaseModel):
    """
    Tashqi API dan kelgan to'liq JSON.
    { id, title, audioUrl, audioDurationSeconds, difficulty, totalQuestions, part1…part4 }
    """
    id: Optional[int] = None
    title: str
    audioUrl: Optional[str] = None
    audioDurationSeconds: Optional[int] = None
    difficulty: Optional[str] = "MEDIUM"
    totalQuestions: Optional[int] = 40
    is_free: Optional[bool] = False
    part1: Optional[_JsonSection] = None
    part2: Optional[_JsonSection] = None
    part3: Optional[_JsonSection] = None
    part4: Optional[_JsonSection] = None
    model_config = {"extra": "allow"}


# ══════════════════════════════════════════════════════════════════════
# Correct-answer patch (import dan keyingi to'ldirish)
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
    section_id: Optional[int] = None   # PART scope da majburiy


class StartAttemptOut(BaseModel):
    attempt_id: int
    test_id: str
    mode: AttemptModeEnum
    scope: AttemptScopeEnum
    is_retake: bool
    started_at: datetime
    model_config = {"from_attributes": True}


class AnswerIn(BaseModel):
    sub_question_id: int
    given_answer: Optional[str] = None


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
    section_number: int
    model_config = {"from_attributes": True}


class SectionStatOut(BaseModel):
    section_number: int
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
    total_questions: int
    correct_count: int
    incorrect_count: int
    unanswered_count: int
    score_percent: float
    band_score: Optional[float]
    time_spent_sec: Optional[int]
    started_at: datetime
    finished_at: Optional[datetime]
    question_results: List[QuestionResultOut] = []
    section_stats: List[SectionStatOut] = []
    question_type_stats: List[QuestionTypeStatOut] = []
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════
# Analysis
# ══════════════════════════════════════════════════════════════════════


class AttemptAnalysisOut(BaseModel):
    attempt_id: int
    question_type_breakdown: Dict[str, Any]
    section_breakdown: Dict[str, Any]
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
# ══════════════════════════════════════════════════════════════════════


class SuccessResponse(BaseModel):
    success: bool = True
    message: str
