<<<<<<< HEAD
# app/modules/auth/models.py
import enum
import secrets
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Table,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid as UuidType
=======
import uuid
import enum
import secrets
from datetime import datetime, timezone

from sqlalchemy import (
    Enum as SAEnum,
    String,
    ForeignKey,
    Table,
    Column,
    UniqueConstraint,
    Index,
    Boolean,
    DateTime,
    Integer,
    JSON,
)
from sqlalchemy.types import (
    Uuid as UuidType,
)  # ✅ SQLite + PostgreSQL ikkisida ham ishlaydi
from sqlalchemy.orm import Mapped, mapped_column, relationship
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from app.core.database import Base


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _gen_public_id() -> str:
    return str(secrets.randbelow(90_000_000) + 10_000_000)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
=======
# =====================================================
# 🔧 UTILS
# =====================================================


def generate_public_id() -> str:
    return str(secrets.randbelow(90000000) + 10000000)


# =====================================================
# 📌 ENUMS
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class UserStatus(str, enum.Enum):
    PENDING = "pending"
    ACTIVE = "active"
    BLOCKED = "blocked"


class AuthProvider(str, enum.Enum):
    EMAIL = "email"
    GOOGLE = "google"
    TELEGRAM = "telegram"


class AuthAction(str, enum.Enum):
<<<<<<< HEAD
    REGISTER = "register"
    LOGIN = "login"
    LOGOUT = "logout"
=======
    LOGIN = "login"
    LOGOUT = "logout"
    REGISTER = "register"
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    REFRESH = "refresh"
    PASSWORD_CHANGE = "password_change"


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Mixin
# ---------------------------------------------------------------------------
=======
# =====================================================
# ⏱ MIXIN
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
<<<<<<< HEAD
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        onupdate=_utcnow,
        nullable=False,
    )


# ---------------------------------------------------------------------------
# Role
# ---------------------------------------------------------------------------
=======
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


# =====================================================
# 👑 ROLE
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class Role(Base, TimestampMixin):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
<<<<<<< HEAD
    description: Mapped[Optional[str]] = mapped_column(String(255))
=======
    description: Mapped[str | None] = mapped_column(String(255))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    users: Mapped[list["User"]] = relationship(
        secondary="user_roles", back_populates="roles"
    )


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# User ↔ Role  (association table)
# ---------------------------------------------------------------------------
=======
# =====================================================
# 🔗 USER-ROLE
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", UuidType, ForeignKey("users.id", ondelete="CASCADE")),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE")),
    UniqueConstraint("user_id", "role_id"),
)


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
=======
# =====================================================
# 👤 USER
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UuidType, primary_key=True, default=uuid.uuid4
    )
    public_id: Mapped[str] = mapped_column(
<<<<<<< HEAD
        String(16), unique=True, index=True, default=_gen_public_id
    )

    # Auth credentials
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(50), unique=True, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255))

    # Social IDs
    google_id: Mapped[Optional[str]] = mapped_column(
        String(255), unique=True, index=True
    )
    telegram_id: Mapped[Optional[str]] = mapped_column(
        String(50), unique=True, index=True
    )

    # Profile
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    avatar: Mapped[Optional[str]] = mapped_column(String(500))

    # Status flags
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    phone_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[UserStatus] = mapped_column(
        SAEnum(UserStatus), default=UserStatus.ACTIVE, nullable=False
    )

    # Subscription
    subscription_tier: Mapped[str] = mapped_column(
        String(20), default="FREE", nullable=False, index=True
    )
    subscription_tier_expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True)
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Misc
    meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Gamification
    xp: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=1, server_default="1", nullable=False)
    streak: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)

    # Referrals
    referral_code: Mapped[Optional[str]] = mapped_column(
        String(32), unique=True, index=True
    )
    referred_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UuidType, ForeignKey("users.id"), nullable=True, index=True
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------
    roles: Mapped[list["Role"]] = relationship(
        secondary="user_roles", lazy="selectin", back_populates="users"
=======
        String(16), unique=True, index=True, default=generate_public_id
    )

    # AUTH
    email: Mapped[str | None] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(50), unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))

    # PROFILE
    full_name: Mapped[str | None] = mapped_column(String(255))
    avatar: Mapped[str | None] = mapped_column(String(500))
    telegram_id: Mapped[str | None] = mapped_column(String(50), unique=True, index=True)
    google_id: Mapped[str | None] = mapped_column(String(255), unique=True, index=True)

    # STATUS
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    phone_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[UserStatus] = mapped_column(
        SAEnum(UserStatus), default=UserStatus.ACTIVE
    )

    # SUBSCRIPTION TIER
    # FREE → tekin testlar; PREMIUM → barcha testlar; PRO → EXAM mode
    subscription_tier: Mapped[str] = mapped_column(
        String(20), nullable=False, default="FREE", index=True
    )
    subscription_tier_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # META
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    meta: Mapped[dict] = mapped_column(JSON, default=dict)

    # RELATIONS
    roles: Mapped[list["Role"]] = relationship(
        secondary="user_roles",
        lazy="selectin",
        back_populates="users",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    )
    sessions: Mapped[list["Session"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    accounts: Mapped[list["SocialAccount"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
<<<<<<< HEAD
    quotas = relationship(
        "UserQuota",
        back_populates="user",
        cascade="all, delete-orphan",
        # UserQuota.user back-populates to this relationship
    )
    subscriptions = relationship(
        "Subscription", back_populates="user", cascade="all, delete-orphan"
    )
    payments = relationship(
        "Payment", back_populates="user", cascade="all, delete-orphan"
    )
    notifications = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )
=======
    devices: Mapped[list["Device"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    subscriptions = relationship(
        "Subscription", back_populates="user", cascade="all, delete-orphan"
    )

    payments = relationship(
        "Payment", back_populates="user", cascade="all, delete-orphan"
    )

    notifications = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    notification_settings = relationship(
        "NotificationSetting",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    subscription_requests = relationship(
        "SubscriptionRequest",
<<<<<<< HEAD
        primaryjoin="SubscriptionRequest.user_id == User.id",
        foreign_keys="[SubscriptionRequest.user_id]",
        back_populates="user",
    )
    listening_attempts = relationship("ListeningAttempt", back_populates="user")
    reading_attempts = relationship("ReadingAttempt", back_populates="user")
    exams_created = relationship("Exam", back_populates="created_by")
    referred_by = relationship(
        "User",
        remote_side=[id],
        foreign_keys=[referred_by_id],
        back_populates="referrals",
    )
    referrals = relationship(
        "User",
        foreign_keys=[referred_by_id],
        back_populates="referred_by",
    )


# ---------------------------------------------------------------------------
# Session
# ---------------------------------------------------------------------------
=======
        foreign_keys="SubscriptionRequest.user_id",  # 👈 REQUIRED
        back_populates="user",
    )
    test_attempts = relationship("UserTestAttempt", back_populates="user")


# =====================================================
# 📱 DEVICE
# =====================================================


class Device(Base, TimestampMixin):
    __tablename__ = "devices"

    id: Mapped[uuid.UUID] = mapped_column(
        UuidType, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    fingerprint: Mapped[str] = mapped_column(String(255), index=True)
    user_agent: Mapped[str | None] = mapped_column(String(500))
    ip_address: Mapped[str | None] = mapped_column(String(50))
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="devices")


# =====================================================
# 🔐 SESSION
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class Session(Base, TimestampMixin):
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UuidType, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
<<<<<<< HEAD

=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    refresh_token_jti: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    refresh_token_hash: Mapped[str] = mapped_column(String(255))
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
<<<<<<< HEAD
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    ip_address: Mapped[Optional[str]] = mapped_column(String(50))
    user_agent: Mapped[Optional[str]] = mapped_column(String(500))
=======
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ip_address: Mapped[str | None] = mapped_column(String(50))
    user_agent: Mapped[str | None] = mapped_column(String(500))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    user: Mapped["User"] = relationship(back_populates="sessions")


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Social Account
# ---------------------------------------------------------------------------
=======
# =====================================================
# 🌐 SOCIAL ACCOUNT
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class SocialAccount(Base, TimestampMixin):
    __tablename__ = "social_accounts"
<<<<<<< HEAD
    __table_args__ = (UniqueConstraint("provider", "provider_id"),)
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    provider: Mapped[AuthProvider] = mapped_column(SAEnum(AuthProvider))
    provider_id: Mapped[str] = mapped_column(String(255), index=True)
<<<<<<< HEAD
    email: Mapped[Optional[str]] = mapped_column(String(255))
=======
    email: Mapped[str | None] = mapped_column(String(255))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    user: Mapped["User"] = relationship(back_populates="accounts")

<<<<<<< HEAD

# ---------------------------------------------------------------------------
# Auth Log
# ---------------------------------------------------------------------------
=======
    __table_args__ = (UniqueConstraint("provider", "provider_id"),)


# =====================================================
# 📊 AUTH LOG
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class AuthLog(Base):
    __tablename__ = "auth_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
<<<<<<< HEAD
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UuidType, nullable=True, index=True
    )
    action: Mapped[AuthAction] = mapped_column(SAEnum(AuthAction))
    ip_address: Mapped[Optional[str]] = mapped_column(String(50))
    user_agent: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50), default="success")
    error_message: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, index=True
    )


# ---------------------------------------------------------------------------
# Phone Verification
# ---------------------------------------------------------------------------
=======
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UuidType, nullable=True, index=True
    )
    action: Mapped[AuthAction] = mapped_column(SAEnum(AuthAction))
    ip_address: Mapped[str | None] = mapped_column(String(50))
    user_agent: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50))
    error_message: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )


# =====================================================
# 📞 PHONE VERIFICATION
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class PhoneVerification(Base):
    __tablename__ = "phone_verifications"
<<<<<<< HEAD
    __table_args__ = (Index("ix_phone_ver_lookup", "user_id", "phone", "is_used"),)
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    phone: Mapped[str] = mapped_column(String(20), index=True)
    code_hash: Mapped[str] = mapped_column(String(255))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    attempts: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(
<<<<<<< HEAD
        DateTime(timezone=True), default=_utcnow, index=True
    )


# ---------------------------------------------------------------------------
# Password Reset Token
# ---------------------------------------------------------------------------
=======
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    __table_args__ = (
        Index("ix_phone_verification_lookup", "user_id", "phone", "is_used"),
    )


# =====================================================
# 🔑 PASSWORD RESET TOKEN
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
<<<<<<< HEAD
        DateTime(timezone=True), default=_utcnow
=======
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    )

    @staticmethod
    def generate_token() -> str:
        return secrets.token_urlsafe(64)

    @property
    def is_expired(self) -> bool:
<<<<<<< HEAD
        return _utcnow() > self.expires_at.replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# Email Verification Token
# ---------------------------------------------------------------------------


class EmailVerificationToken(Base):
    __tablename__ = "email_verification_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow
    )

    @staticmethod
    def generate_token() -> str:
        return secrets.token_urlsafe(64)

    @property
    def is_expired(self) -> bool:
        return _utcnow() > self.expires_at.replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# Account Setup Token  (for exam-auto-created users)
# ---------------------------------------------------------------------------


class AccountSetupToken(Base):
    __tablename__ = "account_setup_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow
    )

    @staticmethod
    def generate_token() -> str:
        return secrets.token_urlsafe(64)

    @property
    def is_expired(self) -> bool:
        return _utcnow() > self.expires_at.replace(tzinfo=timezone.utc)
=======
        return datetime.now(timezone.utc) > self.expires_at
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
