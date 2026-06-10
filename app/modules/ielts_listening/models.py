# app/modules/ielts_listening/models.py
# SQLAlchemy ORM modellari — IELTS Listening

from __future__ import annotations

import enum
import random
import string
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base, UUIDType


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class DifficultyEnum(str, enum.Enum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"


class QuestionTypeEnum(str, enum.Enum):
    """All question types used in listening tests."""
    NOTE_COMPLETION        = "NOTE_COMPLETION"
    FORM_COMPLETION        = "FORM_COMPLETION"
    SENTENCE_COMPLETION    = "SENTENCE_COMPLETION"
    MULTIPLE_CHOICE        = "MULTIPLE_CHOICE"
    MATCHING_FEATURES      = "MATCHING_FEATURES"
    MATCHING_INFORMATION   = "MATCHING_INFORMATION"
    MAP_LABELLING          = "MAP_LABELLING"
    PLAN_LABELLING         = "PLAN_LABELLING"
    DIAGRAM_LABELLING      = "DIAGRAM_LABELLING"
    TABLE_COMPLETION       = "TABLE_COMPLETION"
    SUMMARY_COMPLETION     = "SUMMARY_COMPLETION"
    SHORT_ANSWER           = "SHORT_ANSWER"
    TRUE_FALSE_NOT_GIVEN   = "TRUE_FALSE_NOT_GIVEN"


class AnswerStatusEnum(str, enum.Enum):
    CORRECT    = "CORRECT"
    INCORRECT  = "INCORRECT"
    UNANSWERED = "UNANSWERED"


class AttemptModeEnum(str, enum.Enum):
    PRACTICE = "PRACTICE"   # Cheksiz urinish — FREE+
    EXAM     = "EXAM"       # Faqat 1 marta   — PRO only


class AttemptScopeEnum(str, enum.Enum):
    FULL = "FULL"   # Butun test (4 section)
    PART = "PART"   # Bitta section — PREMIUM / PRO


class SubscriptionTierEnum(str, enum.Enum):
    FREE      = "FREE"
    PREMIUM   = "PREMIUM"
    PRO       = "PRO"
    GRANDFATHERED = "GRANDFATHERED"


# ---------------------------------------------------------------------------
# ID generator
# ---------------------------------------------------------------------------


def _gen_id() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


# ---------------------------------------------------------------------------
# ListeningTest
# ---------------------------------------------------------------------------


class ListeningTest(Base):
    """
    Bitta full IELTS Listening testi.
    JSON: { id, title, audioUrl, audioDurationSeconds, difficulty, totalQuestions, part1…part4 }
    """

    __tablename__ = "listening_tests"

    id = Column(String(8), primary_key=True, default=_gen_id, index=True)
    title = Column(String(255), nullable=False)
    audio_url = Column(String(1000), nullable=True)
    audio_duration_seconds = Column(Integer, nullable=True)
    difficulty = Column(SAEnum(DifficultyEnum), default=DifficultyEnum.MEDIUM, nullable=False)
    total_questions = Column(Integer, default=40, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_free = Column(Boolean, default=False, nullable=False)
    question_types = Column(JSON, nullable=True, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, default=datetime.now(timezone.utc),
        onupdate=datetime.now(timezone.utc), nullable=True
    )

    sections = relationship(
        "ListeningSection",
        back_populates="test",
        cascade="all, delete-orphan",
        order_by="ListeningSection.section_number",
        lazy="selectin",
    )
    attempts = relationship(
        "ListeningAttempt",
        back_populates="test",
        cascade="all, delete-orphan",
    )


# ---------------------------------------------------------------------------
# ListeningSection  (Part 1 / 2 / 3 / 4)
# ---------------------------------------------------------------------------


class ListeningSection(Base):
    """
    One section of a test — a single audio segment and its question groups.
    JSON: part1 { id, section, title, questions: [...] }
    """

    __tablename__ = "listening_sections"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(
        String(8), ForeignKey("listening_tests.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    section_number = Column(Integer, nullable=False)   # 1 | 2 | 3 | 4
    title = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    total_questions = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    test = relationship("ListeningTest", back_populates="sections")
    question_groups = relationship(
        "ListeningQuestionGroup",
        back_populates="section",
        cascade="all, delete-orphan",
        order_by="ListeningQuestionGroup.question_number",
        lazy="selectin",
    )


# ---------------------------------------------------------------------------
# ListeningQuestionGroup
# ---------------------------------------------------------------------------


class ListeningQuestionGroup(Base):
    """
    A group of questions sharing the same instruction and question type.
    JSON: { id, questionNumber, type, questionText, instruction, points, questions, options }
    """

    __tablename__ = "listening_question_groups"

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(
        Integer, ForeignKey("listening_sections.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    question_number = Column(Integer, nullable=False)   # first question number in this group
    type = Column(SAEnum(QuestionTypeEnum), nullable=False)
    question_text = Column(Text, nullable=True)         # HTML (blanks bilan)
    instruction = Column(Text, nullable=True)           # HTML instruction
    context = Column(Text, nullable=True)
    image_url = Column(String(1000), nullable=True)
    diagram_data = Column(Text, nullable=True)
    table_data = Column(JSON, nullable=True)
    points = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    section = relationship("ListeningSection", back_populates="question_groups")
    sub_questions = relationship(
        "ListeningSubQuestion",
        back_populates="group",
        cascade="all, delete-orphan",
        order_by="ListeningSubQuestion.question_number",
        lazy="selectin",
    )
    options = relationship(
        "ListeningQuestionOption",
        back_populates="group",
        cascade="all, delete-orphan",
        order_by="ListeningQuestionOption.order_index",
        lazy="selectin",
    )


# ---------------------------------------------------------------------------
# ListeningSubQuestion
# ---------------------------------------------------------------------------


class ListeningSubQuestion(Base):
    """
    Each individual sub-question within a group (global question numbers 1–40).
    JSON: questions[] → { id, questionNumber, type, points }
    """

    __tablename__ = "listening_sub_questions"

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(
        Integer, ForeignKey("listening_question_groups.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    question_number = Column(Integer, nullable=False, index=True)
    question_text = Column(Text, nullable=True)
    correct_answer = Column(String(500), nullable=True)   # userlarga berilmaydi
    explanation = Column(Text, nullable=True)
    points = Column(Integer, default=1, nullable=False)

    group = relationship("ListeningQuestionGroup", back_populates="sub_questions")
    user_answers = relationship(
        "ListeningUserAnswer",
        back_populates="sub_question",
        cascade="all, delete-orphan",
    )


# ---------------------------------------------------------------------------
# ListeningQuestionOption
# ---------------------------------------------------------------------------


class ListeningQuestionOption(Base):
    """
    MCQ / Matching variantlari.
    JSON: options[] → { id, optionKey, optionText, orderIndex }
    """

    __tablename__ = "listening_question_options"

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(
        Integer, ForeignKey("listening_question_groups.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    option_key = Column(String(10), nullable=False)      # "A", "B", "C" …
    option_text = Column(Text, nullable=False)
    is_correct = Column(Boolean, default=False, nullable=False)
    order_index = Column(Integer, default=0, nullable=False)
    explanation = Column(Text, nullable=True)

    group = relationship("ListeningQuestionGroup", back_populates="options")


# ---------------------------------------------------------------------------
# ListeningAttempt
# ---------------------------------------------------------------------------


class ListeningAttempt(Base):
    """
    A user's single test attempt.
    scope=FULL → 4 sections | scope=PART → one section (PREMIUM/PRO)
    mode=PRACTICE → unlimited | mode=EXAM → one time (PRO only)
    """

    __tablename__ = "listening_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        UUIDType, ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    test_id = Column(
        String(8), ForeignKey("listening_tests.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    section_id = Column(
        Integer, ForeignKey("listening_sections.id", ondelete="SET NULL"),
        nullable=True, index=True,
    )
    mode  = Column(SAEnum(AttemptModeEnum),  default=AttemptModeEnum.PRACTICE,  nullable=False)
    scope = Column(SAEnum(AttemptScopeEnum), default=AttemptScopeEnum.FULL, nullable=False)

    # Bu attempt "retake" mi yoki birinchi marta kirish?
    is_retake = Column(Boolean, default=False, nullable=False)

    started_at   = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    finished_at  = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Boolean, default=False, nullable=False)

    # Denormalized natija
    total_questions  = Column(Integer, default=0,   nullable=False)
    correct_count    = Column(Integer, default=0,   nullable=False)
    incorrect_count  = Column(Integer, default=0,   nullable=False)
    unanswered_count = Column(Integer, default=0,   nullable=False)
    score_percent    = Column(Float,   default=0.0, nullable=False)
    band_score       = Column(Float,   nullable=True)
    time_spent_sec   = Column(Integer, nullable=True)

    user    = relationship("User",             back_populates="listening_attempts")
    test    = relationship("ListeningTest",    back_populates="attempts")
    section = relationship("ListeningSection", foreign_keys=[section_id])
    question_answers = relationship(
        "ListeningUserAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    analysis = relationship(
        "ListeningAttemptAnalysis",
        back_populates="attempt",
        uselist=False,
        cascade="all, delete-orphan",
    )


# ---------------------------------------------------------------------------
# ListeningUserAnswer
# ---------------------------------------------------------------------------


class ListeningUserAnswer(Base):
    """User's answer to each sub-question."""

    __tablename__ = "listening_user_answers"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(
        Integer, ForeignKey("listening_attempts.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    sub_question_id = Column(
        Integer, ForeignKey("listening_sub_questions.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    given_answer = Column(String(500), nullable=True)
    status = Column(
        SAEnum(AnswerStatusEnum), default=AnswerStatusEnum.UNANSWERED, nullable=False
    )
    answered_at = Column(DateTime(timezone=True), nullable=True)

    attempt      = relationship("ListeningAttempt",     back_populates="question_answers")
    sub_question = relationship("ListeningSubQuestion", back_populates="user_answers")


# ---------------------------------------------------------------------------
# ListeningAttemptAnalysis
# ---------------------------------------------------------------------------


class ListeningAttemptAnalysis(Base):
    """Automatic analysis generated after an attempt. One-to-one."""

    __tablename__ = "listening_attempt_analyses"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(
        Integer, ForeignKey("listening_attempts.id", ondelete="CASCADE"),
        nullable=False, unique=True, index=True,
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # { "NOTE_COMPLETION": { "correct": 3, "incorrect": 1, "total": 4, "accuracy_pct": 75.0 } }
    question_type_breakdown = Column(JSON, nullable=False, default=dict)

    # { "1": { "correct": 5, "incorrect": 2, "total": 8, "accuracy_pct": 62.5, "title": "…" } }
    section_breakdown = Column(JSON, nullable=False, default=dict)

    # ["NOTE_COMPLETION", "MATCHING_FEATURES"]  — accuracy < 60%
    weak_question_types = Column(JSON, nullable=False, default=list)

    per_question_detail = Column(JSON, nullable=False, default=list)
    avg_time_per_question_sec = Column(Float, nullable=True)

    attempt = relationship("ListeningAttempt", back_populates="analysis")
