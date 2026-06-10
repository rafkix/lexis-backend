# app/modules/quota/service.py
"""
QuotaService — separate weekly limit per test type.

Tier limits (weekly):
  FREE    → Reading:5, Listening:5, Writing:1,  Speaking: none
  PRO     → Reading:15, Listening:15, Writing:5, Speaking:5 (yuz-yuz)
  PREMIUM → Reading:30, Listening:30, Writing:20, Speaking:5 (AI baholash)
"""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Dict, Optional
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from .models import QuotaConfig, QuotaWindowType, UserQuota, TestTypeEnum
from .schemas import QuotaConfigOut, QuotaConfigUpdate, QuotaItemOut, QuotaOut

# ── Hardcoded defaults ────────────────────────────────────────────────────────
# (tier, test_type) → limit  |  -1 = unlimited  |  None = not allowed

_DEFAULTS: dict[str, dict[str, Optional[int]]] = {
    "FREE": {
        "READING": 5,
        "LISTENING": 5,
        "WRITING": 1,
        "SPEAKING": None,
    },
    "PRO": {
        "READING": 15,
        "LISTENING": 15,
        "WRITING": 5,
        "SPEAKING": 5,
    },
    "PREMIUM": {
        "READING": 30,
        "LISTENING": 30,
        "WRITING": 20,
        "SPEAKING": 5,
    },
    "GRANDFATHERED": {
        "READING": 5,
        "LISTENING": 5,
        "WRITING": 1,
        "SPEAKING": None,
    },
}

_PREMIUM_TIERS = {"PREMIUM", "PRO"}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _next_monday() -> datetime:
    now = _utcnow()
    days_ahead = (7 - now.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    return (now + timedelta(days=days_ahead)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )


def _next_month_first() -> datetime:
    now = _utcnow()
    if now.month == 12:
        return now.replace(
            year=now.year + 1, month=1, day=1, hour=0, minute=0, second=0, microsecond=0
        )
    return now.replace(
        month=now.month + 1, day=1, hour=0, minute=0, second=0, microsecond=0
    )


def _next_reset(window_type: QuotaWindowType) -> datetime:
    """Window type asosida keyingi reset vaqtini qaytaradi."""
    if window_type == QuotaWindowType.MONTHLY:
        return _next_month_first()
    return _next_monday()  # default: WEEKLY


async def _get_limit(db: AsyncSession, tier: str, test_type: str) -> Optional[int]:
    """Fetches limit from DB; falls back to hardcoded default if not found."""
    res = await db.execute(
        select(QuotaConfig).where(
            QuotaConfig.tier == tier.upper(),
            QuotaConfig.test_type == test_type.upper(),
        )
    )
    cfg = res.scalar_one_or_none()
    if cfg:
        return cfg.limit
    return _DEFAULTS.get(tier.upper(), _DEFAULTS["FREE"]).get(test_type.upper())


class QuotaService:
    # ------------------------------------------------------------------
    # GET OR CREATE  (auth/service.py dan chaqiriladi — alias)
    # ------------------------------------------------------------------

    @staticmethod
    async def get_or_create(db: AsyncSession, user_id: UUID, user_tier: str) -> None:
        """
        Creates quota rows for all test types for the user (if they don't exist yet).
        auth/service.py register/google_auth/telegram_auth dan chaqiriladi.
        """
        tier = (user_tier or "FREE").upper()
        is_gran = tier == "GRANDFATHERED"
        for test_type in TestTypeEnum:
            limit = await _get_limit(db, tier, test_type.value)
            if limit is None:
                continue  # this test type is not available for this tier — skip
            await QuotaService._get_or_create_row(
                db, user_id, tier, test_type.value, is_gran
            )

    # ------------------------------------------------------------------
    # GET ALL QUOTAS for a user
    # ------------------------------------------------------------------

    @staticmethod
    async def get_or_create_all(
        db: AsyncSession, user_id: UUID, user_tier: str
    ) -> QuotaOut:
        """Returns the quota status for all test types for the given user."""
        tier = (user_tier or "FREE").upper()
        is_premium = tier in _PREMIUM_TIERS
        is_grandfathered = tier == "GRANDFATHERED"

        quotas: Dict[str, Optional[QuotaItemOut]] = {}

        for test_type in TestTypeEnum:
            limit = await _get_limit(db, tier, test_type.value)

            if limit is None:
                quotas[test_type.value] = None
                continue

            quota_row = await QuotaService._get_or_create_row(
                db, user_id, tier, test_type.value, is_grandfathered
            )

            remaining = -1 if limit == -1 else max(0, limit - quota_row.used)

            quotas[test_type.value] = QuotaItemOut(
                test_type=test_type.value,
                used=quota_row.used,
                limit=limit,
                remaining=remaining,
                resets_at=quota_row.resets_at,
                window_type=quota_row.window_type.value,
            )

        return QuotaOut(tier=tier.lower(), is_premium=is_premium, quotas=quotas)

    # ------------------------------------------------------------------
    # CHECK & CONSUME
    # ------------------------------------------------------------------

    @staticmethod
    async def check_and_consume(
        db: AsyncSession,
        user_id: UUID,
        user_tier: str,
        test_type: str = "READING",
        is_retake: bool = False,
    ) -> None:
        """
        Checks quota for the given test_type and consumes 1 unit.
        If is_retake=True, a different cost may be applied in the future.
        """
        tier = (user_tier or "FREE").upper()
        tt = test_type.upper()

        if tt == "SPEAKING" and tier not in _PREMIUM_TIERS:
            raise HTTPException(
                status_code=403,
                detail=f"Speaking faqat PRO va PREMIUM foydalanuvchilari uchun mavjud. Sizning tier: {tier}.",
            )

        limit = await _get_limit(db, tier, tt)

        if limit is None:
            raise HTTPException(
                status_code=403,
                detail=f"{tt} test type is not available for your current tier ({tier}).",
            )

        if limit == -1:
            return  # Unlimited

        is_gran = tier == "GRANDFATHERED"
        quota_row = await QuotaService._get_or_create_row(
            db, user_id, tier, tt, is_gran
        )

        # Future: apply 0.5 or 2 cost for retakes
        cost = 1

        if quota_row.used + cost > limit:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "quota_exceeded",
                    "message": f"Haftalik {tt.lower()} limiti tugadi. "
                    f"Keyingi resetgacha kuting.",
                    "quota": {
                        "test_type": tt,
                        "used": quota_row.used,
                        "limit": limit,
                        "resets_at": quota_row.resets_at.isoformat(),
                        "cost": cost,
                    },
                },
            )

        result = await db.execute(
            update(UserQuota)
            .where(
                UserQuota.id == quota_row.id,
                UserQuota.used <= limit - cost,
            )
            .values(used=UserQuota.used + cost)
        )
        if result.rowcount != 1:
            await db.rollback()
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "quota_exceeded",
                    "message": f"Haftalik {tt.lower()} limiti tugadi.",
                },
            )
        await db.commit()

    # ------------------------------------------------------------------
    # RESET EXPIRED  (called by scheduler)
    # ------------------------------------------------------------------

    @staticmethod
    async def reset_expired(db: AsyncSession) -> int:
        """Resets all expired quota rows."""
        now = _utcnow()
        res = await db.execute(select(UserQuota).where(UserQuota.resets_at <= now))
        rows = res.scalars().all()
        count = 0
        for row in rows:
            row.used = 0
            # calculate correct reset time based on window_type
            row.resets_at = _next_reset(row.window_type)
            count += 1
        if count:
            await db.commit()
        return count

    # ------------------------------------------------------------------
    # INTERNAL helper
    # ------------------------------------------------------------------

    @staticmethod
    async def _get_or_create_row(
        db: AsyncSession,
        user_id: UUID,
        tier: str,
        test_type: str,
        is_grandfathered: bool,
    ) -> UserQuota:
        """Gets or creates a UserQuota row; resets it if the window has expired."""
        res = await db.execute(
            select(UserQuota).where(
                UserQuota.user_id == user_id,
                UserQuota.test_type == test_type,
            )
        )
        row = res.scalar_one_or_none()
        now = _utcnow()

        if row is None:
            # DB dan window_type config olish
            cfg_res = await db.execute(
                select(QuotaConfig).where(
                    QuotaConfig.tier == tier,
                    QuotaConfig.test_type == test_type,
                )
            )
            cfg = cfg_res.scalar_one_or_none()
            window = cfg.window_type if cfg else QuotaWindowType.WEEKLY

            row = UserQuota(
                user_id=user_id,
                test_type=TestTypeEnum(test_type),
                used=0,
                window_type=window,
                resets_at=_next_reset(window),
                tier=tier,
                is_grandfathered=is_grandfathered,
            )
            db.add(row)
            await db.commit()
            await db.refresh(row)
        else:
            changed = False
            # calculate correct reset time based on window_type
            if row.resets_at.replace(tzinfo=timezone.utc) <= now:
                row.used = 0
                row.resets_at = _next_reset(row.window_type)
                changed = True
            if row.tier != tier:
                row.tier = tier
                row.is_grandfathered = is_grandfathered
                # Yangi tier uchun window_type ham yangilanishi kerak
                cfg_res = await db.execute(
                    select(QuotaConfig).where(
                        QuotaConfig.tier == tier,
                        QuotaConfig.test_type == test_type,
                    )
                )
                cfg = cfg_res.scalar_one_or_none()
                new_window = cfg.window_type if cfg else QuotaWindowType.WEEKLY
                if row.window_type != new_window:
                    row.window_type = new_window
                    row.resets_at = _next_reset(new_window)
                changed = True
            if changed:
                await db.commit()
                await db.refresh(row)

        return row

    # ------------------------------------------------------------------
    # ADMIN — QuotaConfig CRUD
    # ------------------------------------------------------------------

    @staticmethod
    async def list_configs(db: AsyncSession) -> list[QuotaConfigOut]:
        res = await db.execute(select(QuotaConfig))
        return [QuotaConfigOut.model_validate(c) for c in res.scalars().all()]

    @staticmethod
    async def upsert_config(
        db: AsyncSession, tier: str, test_type: str, data: QuotaConfigUpdate
    ) -> QuotaConfigOut:
        tier_upper = tier.upper()
        tt_upper = test_type.upper()

        res = await db.execute(
            select(QuotaConfig).where(
                QuotaConfig.tier == tier_upper,
                QuotaConfig.test_type == tt_upper,
            )
        )
        cfg = res.scalar_one_or_none()

        if cfg is None:
            default_limit = (
                _DEFAULTS.get(tier_upper, _DEFAULTS["FREE"]).get(tt_upper) or 0
            )
            cfg = QuotaConfig(
                tier=tier_upper,
                test_type=TestTypeEnum(tt_upper),
                limit=default_limit,
                window_type=QuotaWindowType.WEEKLY,
                is_premium=tier_upper in _PREMIUM_TIERS,
            )
            db.add(cfg)

        if data.limit is not None:
            cfg.limit = data.limit
        if data.window_type is not None:
            cfg.window_type = QuotaWindowType(data.window_type)
        if data.is_premium is not None:
            cfg.is_premium = data.is_premium
        if data.description is not None:
            cfg.description = data.description

        await db.commit()
        await db.refresh(cfg)
        return QuotaConfigOut.model_validate(cfg)

    @staticmethod
    async def admin_reset_user(
        db: AsyncSession, user_id: UUID, user_tier: Optional[str] = None
    ) -> QuotaOut:
        """Admin: resets all quota rows for the given user (creates missing rows too)."""
        if user_tier is None:
            from app.modules.auth.models import User

            user_res = await db.execute(select(User).where(User.id == user_id))
            user = user_res.scalar_one_or_none()
            if user is not None:
                user_tier = user.subscription_tier

        tier = (user_tier or "FREE").upper()
        is_gran = tier == "GRANDFATHERED"

        # Mavjud rowlarni reset qilish
        res = await db.execute(select(UserQuota).where(UserQuota.user_id == user_id))
        rows = res.scalars().all()
        for row in rows:
            row.used = 0
            row.resets_at = _next_reset(row.window_type)
        if rows:
            await db.commit()

        # Yangi tier uchun mavjud bo'lmagan rowlarni yaratish
        existing_types = {
            row.test_type.value if isinstance(row.test_type, TestTypeEnum) else str(row.test_type)
            for row in rows
        }
        for test_type in TestTypeEnum:
            if test_type.value in existing_types:
                continue
            limit = await _get_limit(db, tier, test_type.value)
            if limit is None:
                continue  # bu tier uchun mavjud emas
            await QuotaService._get_or_create_row(
                db, user_id, tier, test_type.value, is_gran
            )

        return await QuotaService.get_or_create_all(db, user_id, user_tier)
