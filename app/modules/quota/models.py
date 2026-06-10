# app/modules/quota/models.py
"""
Quota system – separate limit per test type.

Tier limits (weekly):
┌─────────────┬─────────┬───────────┬─────────┬──────────────────────┐
│ Tier        │ Reading │ Listening │ Writing │ Speaking             │
├─────────────┼─────────┼───────────┼─────────┼──────────────────────┤
│ FREE        │    5    │     5     │    1    │ none                 │
│ PRO         │   15    │    15     │    5    │ 5 (yuz-yuz)          │
│ PREMIUM     │   30    │    30     │   20    │ 5 (AI baholash)      │
└─────────────┴─────────┴───────────┴─────────┴──────────────────────┘
"""

from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base, UUIDType


class QuotaWindowType(str, enum.Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class TestTypeEnum(str, enum.Enum):
    READING = "READING"
    LISTENING = "LISTENING"
    WRITING = "WRITING"
    SPEAKING = "SPEAKING"


class UserQuota(Base):
    """
    One quota row per user + test type.
    user_id + test_type = unique.
    """

    __tablename__ = "user_quotas"
    __table_args__ = (
        UniqueConstraint("user_id", "test_type", name="uq_user_quota_type"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        UUIDType,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    test_type = Column(SAEnum(TestTypeEnum), nullable=False)

    used = Column(Integer, nullable=False, default=0)
    window_type = Column(
        SAEnum(QuotaWindowType), nullable=False, default=QuotaWindowType.WEEKLY
    )
    resets_at = Column(DateTime(timezone=True), nullable=False)

    # Tier snapshot
    tier = Column(String(20), nullable=False, default="FREE")
    is_grandfathered = Column(Boolean, nullable=False, default=False)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    user = relationship("User", back_populates="quotas")


class QuotaConfig(Base):
    """
    Admin-managed quota configuration.
    tier + test_type = unique.
    """

    __tablename__ = "quota_configs"
    __table_args__ = (
        UniqueConstraint("tier", "test_type", name="uq_quota_config_tier_type"),
    )

    id = Column(Integer, primary_key=True)
    tier = Column(String(20), nullable=False)
    test_type = Column(SAEnum(TestTypeEnum), nullable=False)

    limit = Column(Integer, nullable=False, default=5)  # -1 = unlimited
    window_type = Column(
        SAEnum(QuotaWindowType), nullable=False, default=QuotaWindowType.WEEKLY
    )
    is_premium = Column(Boolean, nullable=False, default=False)
    description = Column(String(255), nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
