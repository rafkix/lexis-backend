import uuid
import enum
from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field, model_validator


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


# =====================================================
# 📝 EXAM SCHEMAS
# =====================================================


class ExamBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    exam_date: datetime
    start_time: datetime
    end_time: datetime
    duration_minutes: int = Field(default=120, ge=1)
    max_participants: int | None = Field(default=None, ge=1)
    location: str | None = None
    instructions: str | None = None

    # end_time must be after start_time
    @model_validator(mode="after")
    def validate_times(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class ExamCreate(ExamBase):
    pass


class ExamUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    exam_date: datetime | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=1)
    max_participants: int | None = Field(default=None, ge=1)
    location: str | None = None
    instructions: str | None = None
    status: str | None = None


class ExamResponse(ExamBase):
    id: uuid.UUID
    status: str
    price: float = 0.0
    created_by_id: uuid.UUID | None = None
    created_at: datetime
    updated_at: datetime
    registrations_count: int = 0

    # model_validator intentionally omitted here to avoid overriding ExamBase validation
    model_config = {"from_attributes": True}


# =====================================================
# 📋 REGISTRATION SCHEMAS
# =====================================================


class ExamRegistrationBase(BaseModel):
    exam_id: uuid.UUID
    full_name: str = Field(..., min_length=1, max_length=255)
    gender: Gender
    # birth_date must be date, not datetime
    birth_date: date
    email: EmailStr
    phone: str | None = Field(default=None, min_length=7, max_length=20)


class ExamRegistrationCreate(ExamRegistrationBase):
    pass


class ExamRegistrationVerify(BaseModel):
    unique_id: str


class ExamRegistrationResponse(BaseModel):
    id: uuid.UUID
    exam_id: uuid.UUID
    full_name: str
    gender: str
    # use date, not datetime
    birth_date: date
    unique_id: str
    email: str
    phone: str | None = None
    status: str
    registered_at: datetime
    attended_at: datetime | None = None
    exam_title: str | None = None

    model_config = {"from_attributes": True}


class ExamRegistrationDetail(ExamRegistrationResponse):
    exam: ExamResponse | None = None


# =====================================================
# 📊 VERIFICATION SCHEMAS
# =====================================================


class ExamVerifyResponse(BaseModel):
    valid: bool
    message: str
    registration: ExamRegistrationResponse | None = None
    exam: ExamResponse | None = None
