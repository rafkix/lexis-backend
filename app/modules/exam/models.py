import uuid
import enum
import secrets
from datetime import date, datetime, timezone

from sqlalchemy import (
    Enum as SAEnum,
    String,
    ForeignKey,
    Boolean,
    DateTime,
    Integer,
    Text,
    Float,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.auth.models import TimestampMixin, User


# =====================================================
# 📌 ENUMS
# =====================================================


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class ExamStatus(str, enum.Enum):
    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class RegistrationStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    ATTENDED = "attended"


# =====================================================
# 🔧 ID GENERATION
# =====================================================


def generate_exam_id(gender: Gender, birth_date: date) -> str:
    """
    Format: G + DDMMYY + HHMM + RRR
    Example: 5290706253045123
        5      → male
        290706 → birth date (29 Jul 2006)
        2530   → current UTC time (25:30)
        123    → random 3 digits
    """
    gender_code = "5" if gender == Gender.MALE else "6"
    birth_part = birth_date.strftime("%d%m%y")
    now = datetime.now(timezone.utc)
    time_part = now.strftime("%H%M")
    random_part = f"{secrets.randbelow(900) + 100}"
    return f"{gender_code}{birth_part}{time_part}{random_part}"


# =====================================================
# 📝 EXAM
# =====================================================


class Exam(Base, TimestampMixin):
    __tablename__ = "exams"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(Text)

    exam_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    duration_minutes: Mapped[int] = mapped_column(Integer, default=120)
    max_participants: Mapped[int | None] = mapped_column(Integer)

    status: Mapped[ExamStatus] = mapped_column(
        SAEnum(ExamStatus), default=ExamStatus.UPCOMING, index=True
    )

    location: Mapped[str | None] = mapped_column(String(255))
    instructions: Mapped[str | None] = mapped_column(Text)

    # Float explicitly imported and used
    price: Mapped[float] = mapped_column(Float, default=0.0)

    # nullable=True FK must use Mapped[uuid.UUID | None], not Mapped[uuid.UUID]
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    registrations: Mapped[list["ExamRegistration"]] = relationship(
        back_populates="exam", cascade="all, delete-orphan"
    )
    created_by: Mapped["User | None"] = relationship(
        "User", back_populates="exams_created"
    )


# =====================================================
# 📋 EXAM REGISTRATION
# =====================================================


class ExamRegistration(Base, TimestampMixin):
    __tablename__ = "exam_registrations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    exam_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("exams.id", ondelete="CASCADE"), index=True
    )

    full_name: Mapped[str] = mapped_column(String(255))
    gender: Mapped[Gender] = mapped_column(SAEnum(Gender))

    # birth_date must be date type, not datetime
    birth_date: Mapped[date] = mapped_column(DateTime(timezone=False))

    unique_id: Mapped[str] = mapped_column(String(20), unique=True, index=True)

    email: Mapped[str] = mapped_column(String(255), index=True)
    phone: Mapped[str | None] = mapped_column(String(20))

    status: Mapped[RegistrationStatus] = mapped_column(
        SAEnum(RegistrationStatus), default=RegistrationStatus.CONFIRMED, index=True
    )

    registered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    attended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    is_free: Mapped[bool] = mapped_column(Boolean, default=False)
    amount_paid: Mapped[float] = mapped_column(Float, default=0.0)

    exam: Mapped["Exam"] = relationship(back_populates="registrations")
