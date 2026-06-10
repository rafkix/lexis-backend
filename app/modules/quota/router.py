# app/modules/quota/router.py

from __future__ import annotations

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.quota.models import TestTypeEnum

from .schemas import QuotaConfigOut, QuotaConfigUpdate, QuotaOut
from .service import QuotaService

router = APIRouter(prefix="/quota", tags=["Quota"])

_401 = {401: {"description": "Not authenticated."}}
_403 = {403: {"description": "Forbidden — admin role required."}}
_404 = {404: {"description": "Not found."}}
_422 = {422: {"description": "Validation error."}}

_VALID_TIERS = {"FREE", "PREMIUM", "PRO", "GRANDFATHERED"}


def _tier(user: User) -> str:
    return getattr(user, "subscription_tier", "FREE") or "FREE"


# ══════════════════════════════════════════════════════════════════════
# User endpoints
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "/me",
    response_model=QuotaOut,
    summary="My current quota status (all test types)",
    description="""
Returns the authenticated user's weekly quota status for all test types.

Tier limits (weekly):
- FREE      → Reading: 5,  Listening: 5,  Writing: 1,  Speaking: none
- PRO       → Reading: 15, Listening: 15, Writing: 5,  Speaking: 5
- PREMIUM   → Reading: 30, Listening: 30, Writing: 20, Speaking: 5
""",
    responses={
        200: {"description": "Quota status returned successfully."},
        **_401,
    },
)
async def get_my_quota(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await QuotaService.get_or_create_all(
        db, current_user.id, _tier(current_user)
    )


# ══════════════════════════════════════════════════════════════════════
# Admin endpoints
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "/admin/configs",
    response_model=List[QuotaConfigOut],
    summary="[ADMIN] List all tier quota configurations",
    description="Returns quota configuration for every tier and test type combination. **Requires admin role.**",
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Quota configs returned successfully."},
        **_401,
        **_403,
    },
)
async def list_configs(db: AsyncSession = Depends(get_db)):
    return await QuotaService.list_configs(db)


@router.put(
    "/admin/configs/{tier}/{test_type}",
    response_model=QuotaConfigOut,
    summary="[ADMIN] Update quota config for a tier and test type",
    description=(
        "Creates or updates the quota limit for a specific `tier` + `test_type` combination. "
        "Valid tiers: `FREE`, `PREMIUM`, `PRO`, `GRANDFATHERED`. "
        "Valid test types: `READING`, `LISTENING`, `WRITING`, `SPEAKING`. "
        "**Requires admin role.**"
    ),
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Quota config updated successfully."},
        **_401,
        **_403,
        **_422,
    },
)
async def upsert_config(
    tier: str = Path(..., description="Subscription tier", pattern="^(FREE|PREMIUM|PRO|GRANDFATHERED)$"),
    test_type: TestTypeEnum = Path(..., description="Test type: READING | LISTENING | WRITING | SPEAKING"),
    payload: QuotaConfigUpdate = ...,
    db: AsyncSession = Depends(get_db),
):
    return await QuotaService.upsert_config(db, tier.upper(), test_type.value, payload)


@router.post(
    "/admin/users/{user_id}/quota/reset",
    response_model=QuotaOut,
    summary="[ADMIN] Reset a user's quota for all test types",
    description="Manually resets the weekly quota counters for the specified user. **Requires admin role.**",
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Quota reset successfully."},
        **_401,
        **_403,
        **_404,
    },
)
async def admin_reset_user_quota(
    user_id: UUID,
    tier: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    return await QuotaService.admin_reset_user(db, user_id, tier)
