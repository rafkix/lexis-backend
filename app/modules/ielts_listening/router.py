# app/modules/ielts_listening/router.py

from __future__ import annotations

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles, get_optional_user
from app.modules.auth.models import User
from app.modules.quota.service import QuotaService

from .models import DifficultyEnum, QuestionTypeEnum
from .schemas import (
    AttemptAnalysisOut,
    AttemptHistoryOut,
    AttemptResultOut,
    JsonTestImport,
    ListeningTestCreate,
    ListeningTestListOut,
    ListeningTestOut,
    ListeningTestWithAnswersOut,
    ProgressOut,
    SetAnswerIn,
    SetOptionCorrectIn,
    StartAttemptIn,
    StartAttemptOut,
    SubQuestionWithAnswerOut,
    SubmitAnswersIn,
    SuccessResponse,
)
from .services import AnalysisService, AttemptService, ListeningTestService, ProgressService

# ── doc helpers ──────────────────────────────────────────────────────
_401 = {401: {"description": "Unauthorized"}}
_403 = {403: {"description": "Forbidden — insufficient subscription"}}
_404 = {404: {"description": "Not found"}}

router = APIRouter(prefix="/ielts/listening", tags=["IELTS Listening"])


def _tier(user: User) -> str:
    return getattr(user, "subscription_tier", "FREE") or "FREE"


# ══════════════════════════════════════════════════════════════════════
# PUBLIC / Tier-aware — Tests
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "/tests",
    response_model=List[ListeningTestListOut],
    summary="List listening tests (FREE tier: free tests only; PREMIUM/PRO: all tests)",
)
async def list_tests(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    free_only: bool = Query(False),
    difficulty: Optional[str] = Query(None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """
    - FREE / unauthenticated → free tests only
    - PREMIUM / PRO → all tests
    """
    tier = _tier(current_user) if current_user else "FREE"
    if tier in ("FREE", "GRANDFATHERED"):
        free_only = True
    return await ListeningTestService.list_tests(db, skip, limit, free_only, difficulty)


@router.get(
    "/tests/{test_id}",
    response_model=ListeningTestOut,
    summary="Test details (questions without correct answers)",
    responses={**_403, **_404},
)
async def get_test(
    test_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Correct answers are not exposed. Authentication is required for premium tests."""
    test = await ListeningTestService.get_test(db, test_id)
    if not test or not test.is_active:
        raise HTTPException(404, "Test not found")
    tier = _tier(current_user) if current_user else "FREE"
    if not test.is_free and tier in ("FREE", "GRANDFATHERED"):
        raise HTTPException(403, "This test is for Premium users")
    return test


# ══════════════════════════════════════════════════════════════════════
# Authenticated (USER role) — Attempts
# ══════════════════════════════════════════════════════════════════════


@router.post(
    "/tests/{test_id}/attempts",
    response_model=StartAttemptOut,
    summary="Start a new attempt — quota and mode checks applied",
    responses={**_401, **_403, **_404},
    status_code=status.HTTP_201_CREATED,
)
async def start_attempt(
    test_id: str,
    payload: StartAttemptIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Starts a new listening attempt. Automatically performs:
    - Quota check and consumption (QuotaService)
    - Mode check (EXAM → PRO only)
    - Scope check (PART → PREMIUM/PRO)
    - Retake detection (checks if a completed attempt already exists)
    """
    from sqlalchemy import select as _select
    from .models import ListeningAttempt as _LA

    prev = await db.execute(
        _select(_LA).where(
            _LA.user_id == current_user.id,
            _LA.test_id == test_id,
            _LA.is_completed == True,
        )
    )
    is_retake = prev.first() is not None
    await QuotaService.check_and_consume(
        db=db,
        user_id=current_user.id,
        user_tier=_tier(current_user),
        test_type="LISTENING",
        is_retake=is_retake,
    )
    return await AttemptService.start(
        db, current_user.id, test_id, payload, _tier(current_user)
    )


@router.post(
    "/attempts/{attempt_id}/submit",
    response_model=AttemptResultOut,
    summary="Submit answers and get result",
    responses={**_401, **_404, 400: {"description": "Already submitted"}},
)
async def submit_attempt(
    attempt_id: int,
    payload: SubmitAnswersIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    attempt = await AttemptService.submit(db, current_user.id, attempt_id, payload)
    return await AttemptService.get_result(db, current_user.id, attempt.id)


@router.get(
    "/attempts/history",
    response_model=List[AttemptHistoryOut],
    summary="My attempt history",
    responses={**_401},
)
async def my_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await AttemptService.user_history(db, current_user.id, skip, limit)


@router.get(
    "/attempts/progress",
    response_model=ProgressOut,
    summary="Band score trend and weak areas (requires test_id query param)",
    responses={**_401, **_404},
)
async def my_progress(
    test_id: str = Query(..., description="Test ID to get progress for"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await ProgressService.get_progress(db, current_user.id, test_id)


@router.get(
    "/attempts/{attempt_id}/result",
    response_model=AttemptResultOut,
    summary="Attempt result",
    responses={**_401, **_404},
)
async def get_result(
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await AttemptService.get_result(db, current_user.id, attempt_id)


@router.get(
    "/attempts/{attempt_id}/analysis",
    response_model=AttemptAnalysisOut,
    summary="Detailed attempt analysis",
    responses={**_401, **_404},
)
async def get_analysis(
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await AnalysisService.get_analysis(db, current_user.id, attempt_id)


# ══════════════════════════════════════════════════════════════════════
# Admin (ADMIN role) — Tests CRUD + import
# ══════════════════════════════════════════════════════════════════════


@router.post(
    "/admin/tests",
    response_model=ListeningTestOut,
    summary="[ADMIN] Create new test (manual)",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def create_test(
    payload: ListeningTestCreate,
    db: AsyncSession = Depends(get_db),
):
    return await ListeningTestService.create_test(db, payload)


@router.post(
    "/admin/tests/import",
    response_model=ListeningTestOut,
    summary="[ADMIN] Import test from JSON (external API format) — audio upload supported",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def import_test(
    payload: JsonTestImport,
    db: AsyncSession = Depends(get_db),
):
    """
    JSON import. Provide the audio URL via payload.audioUrl (S3/CDN URL).
    Audio files are uploaded separately via the /admin/upload/audio endpoint.
    """
    return await ListeningTestService.import_from_json(db, payload)


@router.get(
    "/admin/tests/{test_id}",
    response_model=ListeningTestWithAnswersOut,
    summary="[ADMIN] Get test with correct answers",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def admin_get_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
):
    test = await ListeningTestService.get_test(db, test_id)
    if not test:
        raise HTTPException(404, "Test not found")
    return test


@router.delete(
    "/admin/tests/{test_id}",
    response_model=SuccessResponse,
    summary="[ADMIN] Soft-delete test",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def delete_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
):
    await ListeningTestService.delete_test(db, test_id)
    return SuccessResponse(message="Test deleted")


@router.patch(
    "/admin/sub-questions/{sub_question_id}/answer",
    response_model=SuccessResponse,
    summary="[ADMIN] Set correct answer for sub-question",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def set_correct_answer(
    sub_question_id: int,
    payload: SetAnswerIn,
    db: AsyncSession = Depends(get_db),
):
    await ListeningTestService.set_correct_answer(
        db, sub_question_id, payload.correct_answer, payload.explanation
    )
    return SuccessResponse(message="Answer saved")


@router.patch(
    "/admin/options/{option_id}/correct",
    response_model=SuccessResponse,
    summary="[ADMIN] Set option correctness",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def set_option_correct(
    option_id: int,
    payload: SetOptionCorrectIn,
    db: AsyncSession = Depends(get_db),
):
    await ListeningTestService.set_option_correct(db, option_id, payload.is_correct)
    return SuccessResponse(message="Option updated")


# ══════════════════════════════════════════════════════════════════════
# Admin (ADMIN role) — All attempts
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "/admin/attempts",
    response_model=List[AttemptHistoryOut],
    summary="[ADMIN] All users' attempts (filter by user_id)",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def admin_all_attempts(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    user_id: Optional[UUID] = Query(None, description="Filter by specific user"),
    db: AsyncSession = Depends(get_db),
):
    return await AttemptService.all_history(db, skip, limit, user_id)


@router.get(
    "/admin/attempts/{attempt_id}/analysis",
    response_model=AttemptAnalysisOut,
    summary="[ADMIN] Detailed analysis for any attempt",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def admin_get_analysis(
    attempt_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await AnalysisService.admin_get_analysis(db, attempt_id)
