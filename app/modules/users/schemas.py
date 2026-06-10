<<<<<<< HEAD
# app/modules/users/schemas.py
import re
from datetime import date, datetime
from enum import Enum
from typing import Generic, List, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field, field_validator
=======
import re
from datetime import datetime, date
from typing import Optional, List, Generic, TypeVar
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

T = TypeVar("T")


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Generic envelope
# ---------------------------------------------------------------------------
=======
# =====================================================
# 🔁 GENERIC
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    message: Optional[str] = None


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
=======
# =====================================================
# ENUMS
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class UserStatus(str, Enum):
    ACTIVE = "active"
    BLOCKED = "blocked"
    PENDING = "pending"


class CEFRLevel(str, Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class IELTSGoal(str, Enum):
    UNIVERSITY = "university"
    IMMIGRATION = "immigration"
    WORK = "work"
    PERSONAL = "personal"
    OTHER = "other"


class CEFRGoal(str, Enum):
    TRAVEL = "travel"
    BUSINESS = "business"
    ACADEMIC = "academic"
    DAILY = "daily"
    EXAM = "exam"
    OTHER = "other"


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Meta sub-structures
# ---------------------------------------------------------------------------
=======
# =====================================================
# 📊 META STRUCTURES
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class IELTSMeta(BaseModel):
    current_score: Optional[float] = Field(None, ge=0, le=9)
    listening: Optional[float] = Field(None, ge=0, le=9)
    reading: Optional[float] = Field(None, ge=0, le=9)
    writing: Optional[float] = Field(None, ge=0, le=9)
    speaking: Optional[float] = Field(None, ge=0, le=9)
    target_score: Optional[float] = Field(None, ge=0, le=9)
    target_listening: Optional[float] = Field(None, ge=0, le=9)
    target_reading: Optional[float] = Field(None, ge=0, le=9)
    target_writing: Optional[float] = Field(None, ge=0, le=9)
    target_speaking: Optional[float] = Field(None, ge=0, le=9)
    exam_date: Optional[date] = None
    attempts: Optional[int] = Field(None, ge=0)
    goal: Optional[IELTSGoal] = None
    goal_note: Optional[str] = Field(None, max_length=200)

    @field_validator("current_score", "target_score", mode="before")
    @classmethod
<<<<<<< HEAD
    def round_to_half(cls, v):
        """IELTS scores are rounded to the nearest 0.5."""
        return round(v * 2) / 2 if v is not None else v
=======
    def round_score(cls, v):
        if v is None:
            return v
        return round(v * 2) / 2
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class CEFRMeta(BaseModel):
    level: Optional[CEFRLevel] = None
    target_level: Optional[CEFRLevel] = None
    goal: Optional[CEFRGoal] = None
    goal_note: Optional[str] = Field(None, max_length=200)
    assessed_at: Optional[date] = None


class UserMeta(BaseModel):
    version: int = 1
    bio: Optional[str] = Field(None, max_length=500)
    birth_date: Optional[date] = None
    ielts: Optional[IELTSMeta] = None
    cefr: Optional[CEFRMeta] = None


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# User response
# ---------------------------------------------------------------------------
=======
# =====================================================
# 👤 USER RESPONSE
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class UserResponse(BaseModel):
    id: UUID
    public_id: str
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    phone_verified: bool = False
    avatar: Optional[str] = None
    is_verified: bool
    is_active: bool
    status: UserStatus
    roles: List[str] = Field(default_factory=list)
    meta: Optional[UserMeta] = None
    has_password: bool = False
<<<<<<< HEAD
    subscription_tier: str = "FREE"
    xp: int = 0
    level: int = 1
    streak: int = 0
    referral_code: Optional[str] = None
    referred_by_id: Optional[UUID] = None
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Update profile
# ---------------------------------------------------------------------------


class UpdateProfileRequest(BaseModel):
=======
# =====================================================
# ✏️ UPDATE PROFILE
# =====================================================


class UpdateUserSchema(BaseModel):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    username: Optional[str] = Field(None, min_length=3, max_length=30)
    meta: Optional[UserMeta] = None

    @field_validator("username")
    @classmethod
<<<<<<< HEAD
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
=======
    def validate_username(cls, v):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if v is None:
            return v
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError(
<<<<<<< HEAD
                "Username may only contain letters, numbers, and underscores."
=======
                "Username faqat harf, raqam va _ belgisidan iborat bo'lishi kerak"
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            )
        return v.lower()


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Avatar
# ---------------------------------------------------------------------------


class UpdateAvatarUrlRequest(BaseModel):
=======
# =====================================================
# 🖼 AVATAR
# =====================================================


class UpdateAvatarSchema(BaseModel):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    avatar_url: str = Field(..., min_length=10)

    @field_validator("avatar_url")
    @classmethod
<<<<<<< HEAD
    def must_be_https(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("Avatar URL must start with https://")
        return v


# ---------------------------------------------------------------------------
# Password
# ---------------------------------------------------------------------------


class ChangePasswordRequest(BaseModel):
=======
    def validate_url(cls, v):
        if not re.match(r"^https?://", v):
            raise ValueError("Avatar URL http:// yoki https:// bilan boshlanishi kerak")
        return v


# =====================================================
# 🔐 PASSWORD
# =====================================================


class ChangePasswordSchema(BaseModel):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8)

    @field_validator("new_password")
    @classmethod
<<<<<<< HEAD
    def no_spaces(cls, v: str) -> str:
        if " " in v:
            raise ValueError("Password must not contain spaces.")
        return v


class SetPasswordRequest(BaseModel):
=======
    def validate_password(cls, v):
        if " " in v:
            raise ValueError("Parolda bo'shliq bo'lmasligi kerak")
        return v


class SetPasswordSchema(BaseModel):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    new_password: str = Field(..., min_length=8)

    @field_validator("new_password")
    @classmethod
<<<<<<< HEAD
    def no_spaces(cls, v: str) -> str:
        if " " in v:
            raise ValueError("Password must not contain spaces.")
        return v


# ---------------------------------------------------------------------------
# Account deletion
# ---------------------------------------------------------------------------


class DeleteAccountRequest(BaseModel):
    password: Optional[str] = Field(
        None, description="Required if the account has a password set."
    )


# ---------------------------------------------------------------------------
# Devices / sessions
# ---------------------------------------------------------------------------
=======
    def validate_password(cls, v):
        if " " in v:
            raise ValueError("Parolda bo'shliq bo'lmasligi kerak")
        return v


# =====================================================
# 📱 DEVICE / SESSION
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class DeviceResponse(BaseModel):
    id: UUID
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
<<<<<<< HEAD
    is_revoked: bool = False
    expires_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
=======
    expires_at: Optional[datetime] = None
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    created_at: datetime

    class Config:
        from_attributes = True


<<<<<<< HEAD
class RevokeOtherDevicesRequest(BaseModel):
    current_session_id: str = Field(
        ..., min_length=1, description="Session ID to keep active."
    )


class ReferralSummary(BaseModel):
    referral_code: str
    invited_count: int
    referral_url: Optional[str] = None


# ---------------------------------------------------------------------------
# Phone update  (two-step flow)
# ---------------------------------------------------------------------------

_PHONE_RE = re.compile(r"^\+?[0-9]{7,15}$")


def _clean_phone(raw: str) -> str:
    cleaned = re.sub(r"\s+", "", raw)
    if not _PHONE_RE.match(cleaned):
        raise ValueError("Invalid phone number format.")
    return cleaned


class PhoneUpdateRequestSchema(BaseModel):
    """Step 1 — send an OTP to the new number."""
=======
# =====================================================
# 🔧 MISC
# =====================================================


class RevokeOthersSchema(BaseModel):
    current_session_id: str = Field(..., min_length=1)


class DeleteAccountSchema(BaseModel):
    password: Optional[str] = None


# =====================================================
# 📞 PHONE UPDATE — 2 bosqichli flow
# =====================================================


class PhoneUpdateRequestSchema(BaseModel):
    """1-bosqich: yangi telefon raqam → SMS OTP yuboriladi."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    phone: str = Field(..., min_length=7, max_length=20)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
<<<<<<< HEAD
        return _clean_phone(v)


class PhoneUpdateVerifySchema(BaseModel):
    """Step 2 — confirm the OTP and apply the change."""
=======
        cleaned = re.sub(r"\s+", "", v)
        if not re.match(r"^\+?[0-9]{7,15}$", cleaned):
            raise ValueError("Noto'g'ri telefon raqam formati")
        return cleaned


class PhoneUpdateVerifySchema(BaseModel):
    """2-bosqich: SMS dagi kodni tasdiqlash."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    phone: str = Field(..., min_length=7, max_length=20)
    code: str = Field(..., min_length=4, max_length=8)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
<<<<<<< HEAD
        return _clean_phone(v)
=======
        cleaned = re.sub(r"\s+", "", v)
        if not re.match(r"^\+?[0-9]{7,15}$", cleaned):
            raise ValueError("Noto'g'ri telefon raqam formati")
        return cleaned
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
