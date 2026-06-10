<<<<<<< HEAD
# app/modules/ielts_reading/router.py
=======
# modules/ielts_reading/router.py
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from __future__ import annotations

from typing import List, Optional
from uuid import UUID

<<<<<<< HEAD
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import (
    get_current_user,
    require_roles,
    get_optional_user,
)
from app.modules.auth.models import User
from app.modules.quota.service import QuotaService

from .models import DifficultyEnum, QuestionTypeEnum
=======
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User

from .models import QuestionTypeEnum, SubscriptionTierEnum, UserRoleEnum
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from .schemas import (
    AttemptAnalysisOut,
    AttemptHistoryOut,
    AttemptResultOut,
<<<<<<< HEAD
    JsonTestImport,
    ReadingTestCreate,
    ReadingTestListOut,
    ReadingTestOut,
    ReadingTestWithAnswersOut,
    ProgressOut,
    SetAnswerIn,
    SetOptionCorrectIn,
=======
    ProgressOut,
    ReadingTestCreate,
    ReadingTestListOut,
    ReadingTestOut,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    StartAttemptIn,
    StartAttemptOut,
    SubmitAnswersIn,
    SuccessResponse,
)
from .services import (
    AnalysisService,
    AttemptService,
    ProgressService,
    ReadingTestService,
)

<<<<<<< HEAD
# ── doc helpers ──────────────────────────────────────────────────────
_401 = {401: {"description": "Unauthorized"}}
_403 = {403: {"description": "Forbidden — insufficient subscription"}}
_404 = {404: {"description": "Not found"}}
=======

# ─── Shared response doc blocks ───────────────────────────────────────────────

_400 = {400: {"description": "Bad request — invalid input or business rule violation."}}
_401 = {401: {"description": "Unauthorized — Bearer token is missing or invalid."}}
_403 = {403: {"description": "Forbidden — insufficient role or subscription level."}}
_404 = {404: {"description": "Not found — the requested resource does not exist."}}
_422 = {
    422: {
        "description": "Validation error — request body or query params are malformed."
    }
}


# ─── Subscription tier helper ─────────────────────────────────────────────────


def _get_user_tier(current_user: User) -> SubscriptionTierEnum:
    """
    Resolves the subscription tier from the User model.
    Expects a `subscription_tier` field on User; defaults to FREE if absent.
    """
    tier_value = getattr(current_user, "subscription_tier", None)
    if tier_value is None:
        return SubscriptionTierEnum.FREE
    try:
        return SubscriptionTierEnum(str(tier_value).upper())
    except ValueError:
        return SubscriptionTierEnum.FREE


# ══════════════════════════════════════════════════════════════════════
# Router  →  /ielts/reading/...
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

router = APIRouter(prefix="/ielts/reading", tags=["IELTS Reading"])


<<<<<<< HEAD
def _tier(user: User) -> str:
    return getattr(user, "subscription_tier", "FREE") or "FREE"


# ══════════════════════════════════════════════════════════════════════
# PUBLIC / Tier-aware — Tests
# ══════════════════════════════════════════════════════════════════════
=======
# ─────────────────────────────────────────────────────────────────────
# Tests  (public / tier-aware)
# ─────────────────────────────────────────────────────────────────────
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/tests",
    response_model=List[ReadingTestListOut],
<<<<<<< HEAD
    summary="List reading tests (FREE tier: free tests only; PREMIUM/PRO: all tests)",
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
    return await ReadingTestService.list_tests(db, skip, limit, free_only, difficulty)
=======
    summary="List active reading tests",
    description=(
        "Returns a paginated list of active reading tests. "
        "Passage content is **excluded** for performance.\n\n"
        "**Access rules by subscription tier:**\n"
        "- Unauthenticated or `FREE` users — free tests only (`is_free=true`)\n"
        "- `PREMIUM` / `PRO` users — all active tests\n\n"
        "**Filtering:**\n"
        "- `question_type` — returns only tests that contain the specified question type\n"
        "- `free_only=true` — forces free-tests-only regardless of subscription tier"
    ),
    responses={200: {"description": "List of tests returned successfully."}},
)
async def list_tests(
    skip: int = Query(0, ge=0, description="Number of records to skip."),
    limit: int = Query(
        20, ge=1, le=100, description="Maximum number of records to return."
    ),
    question_type: Optional[QuestionTypeEnum] = Query(
        None,
        description=(
            "Filter by question type (e.g. MULTIPLE_CHOICE, TRUE_FALSE_NOT_GIVEN). "
            "Only tests that contain this question type are returned."
        ),
    ),
    free_only: bool = Query(
        False,
        description="When true, only free tests are returned regardless of the user's subscription tier.",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    user_tier = (
        _get_user_tier(current_user) if current_user else SubscriptionTierEnum.FREE
    )
    tests = await ReadingTestService.list_tests(
        db,
        skip=skip,
        limit=limit,
        user_tier=user_tier,
        question_type_filter=question_type,
        free_only=free_only,
    )
    return [
        ReadingTestListOut(
            id=t.id,
            global_title=t.global_title,
            is_active=t.is_active,
            is_free=t.is_free,
            question_types=t.question_types or [],
            created_at=t.created_at,
            parts_count=len(t.parts),
        )
        for t in tests
    ]
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/tests/{test_id}",
    response_model=ReadingTestOut,
<<<<<<< HEAD
    summary="Test details (questions without correct answers)",
    responses={**_403, **_404},
)
async def get_test(
    test_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Correct answers are not exposed. Authentication is required for premium tests."""
    test = await ReadingTestService.get_test(db, test_id)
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
    Starts a new reading attempt. Automatically performs:
    - Quota check and consumption (QuotaService)
    - Mode check (EXAM → PRO only)
    - Scope check (PART → PREMIUM/PRO)
    - Retake detection (checks if a completed attempt already exists)
    """
    from sqlalchemy import select as _select
    from .models import ReadingAttempt as _RA

    # FIX #1: is_retake bu yerda bir marta hisoblanadi va
    # AttemptService.start ga argument sifatida uzatiladi.
    # services.py da ikkinchi marta DB query qilinmaydi.
    prev = await db.execute(
        _select(_RA).where(
            _RA.user_id == current_user.id,
            _RA.test_id == test_id,
            _RA.is_completed == True,
        )
    )
    is_retake = prev.first() is not None

    # FIX #10: barcha argumentlar keyword sifatida berildi —
    # argument tartib xatosi bartaraf etildi.
    await QuotaService.check_and_consume(
        db=db,
        user_id=current_user.id,
        user_tier=_tier(current_user),
        test_type="READING",
        is_retake=is_retake,
    )
    return await AttemptService.start(
        db=db,
        user_id=current_user.id,
        test_id=test_id,
        payload=payload,
        user_tier=_tier(current_user),
        is_retake=is_retake,
=======
    summary="Get a test by ID",
    description=(
        "Returns a single reading test with full passage content and all question groups.\n\n"
        "**Access rule:** Tests with `is_free=false` require a `PREMIUM` or `PRO` subscription.\n\n"
        "Correct answers are **never** exposed in this response."
    ),
    responses={
        200: {"description": "Test returned successfully."},
        **_403,
        **_404,
    },
)
async def get_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    user_tier = (
        _get_user_tier(current_user) if current_user else SubscriptionTierEnum.FREE
    )
    return await ReadingTestService.get_test(db, test_id, user_tier=user_tier)


# ─────────────────────────────────────────────────────────────────────
# Attempts  (authenticated users)
# ─────────────────────────────────────────────────────────────────────


@router.post(
    "/attempts/start",
    response_model=StartAttemptOut,
    status_code=status.HTTP_201_CREATED,
    summary="Start a new attempt",
    description=(
        "Creates a new test attempt for the authenticated user and returns an `attempt_id` "
        "to be used in subsequent requests.\n\n"
        "**Subscription rules:**\n"
        "- `FREE` — PRACTICE mode only, FULL scope only, free tests only\n"
        "- `PREMIUM` — PRACTICE mode, FULL or PART scope, all tests\n"
        "- `PRO` — everything above plus EXAM mode (one submission per test)\n\n"
        "When `scope=PART`, the `part_id` field is required.\n\n"
        "**Requires USER role.**"
    ),
    responses={
        201: {"description": "Attempt created successfully."},
        **_400,
        **_401,
        **_403,
        **_404,
        **_422,
    },
)
async def start_attempt(
    payload: StartAttemptIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("USER")),
):
    user_tier = _get_user_tier(current_user)
    try:
        attempt = await AttemptService.start(
            db,
            user_id=current_user.id,
            test_id=payload.test_id,
            mode=payload.mode,
            scope=payload.scope,
            part_id=payload.part_id,
            user_tier=user_tier,
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
    return StartAttemptOut(
        attempt_id=attempt.id,
        started_at=attempt.started_at,
        test_id=attempt.test_id,
        mode=attempt.mode,
        scope=attempt.scope,
        part_id=attempt.part_id,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    )


@router.post(
<<<<<<< HEAD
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
=======
    "/attempts/submit",
    response_model=AttemptResultOut,
    summary="Submit answers and receive a graded result",
    description=(
        "Submits all answers for an in-progress attempt, grades them, calculates the IELTS "
        "band score, persists a detailed `AttemptAnalysis`, and returns the full result.\n\n"
        "An attempt can only be submitted **once**. **Requires USER role.**"
    ),
    responses={
        200: {"description": "Answers submitted. Full graded result returned."},
        **_400,
        **_401,
        **_404,
        **_422,
    },
)
async def submit_attempt(
    payload: SubmitAnswersIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("USER")),
):
    try:
        attempt = await AttemptService.submit(
            db, user_id=current_user.id, payload=payload
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
    return await AttemptService.get_result(
        db, attempt_id=attempt.id, user_id=current_user.id, role=UserRoleEnum.USER
    )


# NOTE: Static paths (/history, /progress) must be declared BEFORE the dynamic
# /{attempt_id}/... routes so FastAPI resolves them correctly.
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/attempts/history",
    response_model=List[AttemptHistoryOut],
<<<<<<< HEAD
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
=======
    summary="Get my attempt history",
    description=(
        "Returns the authenticated user's own attempt history, ordered by most recent first. "
        "Each entry includes the `mode` (PRACTICE / EXAM) and `scope` (FULL / PART) of the attempt."
    ),
    responses={
        200: {"description": "Attempt history returned successfully."},
        **_401,
    },
)
async def my_attempt_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await AttemptService.user_history(
        db, user_id=current_user.id, skip=skip, limit=limit
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/attempts/progress",
    response_model=ProgressOut,
<<<<<<< HEAD
    summary="Band score trend and weak areas (requires test_id query param)",
    responses={**_401, **_404},
)
async def my_progress(
    test_id: str = Query(..., description="Test ID to get progress for"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await ProgressService.get_progress(db, current_user.id, test_id)
=======
    summary="Get my progress over time",
    description=(
        "Returns a full progress report across all completed attempts:\n\n"
        "- **band_trend** — band score per attempt over time, including mode and scope\n"
        "- **overall_type_accuracy** — cumulative accuracy per question type\n"
        "- **top_weak_types** — up to 3 question types with accuracy below 60%\n"
        "- **type_trends** — per-question-type accuracy trend over time\n\n"
        "**Requires authentication.**"
    ),
    responses={
        200: {"description": "Progress report returned successfully."},
        **_401,
    },
)
async def my_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await ProgressService.get_progress(db, user_id=current_user.id)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/attempts/{attempt_id}/result",
    response_model=AttemptResultOut,
<<<<<<< HEAD
    summary="Attempt result",
    responses={**_401, **_404},
)
async def get_result(
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await AttemptService.get_result(db, current_user.id, attempt_id)
=======
    summary="Get an attempt result",
    description=(
        "Returns the full graded result for a completed attempt, including a per-question "
        "breakdown with correct answers and explanations.\n\n"
        "- **USER** — can only view their own attempts.\n"
        "- **ADMIN / TEACHER** — can view any user's attempt."
    ),
    responses={
        200: {"description": "Attempt result returned successfully."},
        **_401,
        **_403,
        **_404,
    },
)
async def get_result(
    attempt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_role_names = {r.name.upper() for r in (current_user.roles or [])}
    role = (
        UserRoleEnum.ADMIN
        if user_role_names & {"ADMIN", "TEACHER"}
        else UserRoleEnum.USER
    )
    return await AttemptService.get_result(
        db, attempt_id=attempt_id, user_id=current_user.id, role=role
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/attempts/{attempt_id}/analysis",
    response_model=AttemptAnalysisOut,
<<<<<<< HEAD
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
# Admin (ADMIN role) — Tests CRUD
# ══════════════════════════════════════════════════════════════════════
=======
    summary="Get an attempt analysis",
    description=(
        "Returns a detailed analysis for a completed attempt:\n\n"
        "- **question_type_breakdown** — correct / incorrect / unanswered counts and accuracy per question type\n"
        "- **part_breakdown** — same statistics broken down per passage (Part 1 / 2 / 3)\n"
        "- **weak_question_types** — question types where accuracy fell below 60%\n"
        "- **per_question_detail** — per-question data: type, passage, status, correct answer, "
        "explanation, and the relevant passage excerpt\n"
        "- **avg_time_per_question_sec** — average time spent per question\n\n"
        "The analysis is generated automatically when the attempt is submitted. "
        "**USER** can only view their own attempts; **ADMIN / TEACHER** can view any attempt."
    ),
    responses={
        200: {"description": "Analysis returned successfully."},
        **_400,
        **_401,
        **_403,
        **_404,
    },
)
async def get_analysis(
    attempt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_role_names = {r.name.upper() for r in (current_user.roles or [])}
    role = (
        UserRoleEnum.ADMIN
        if user_role_names & {"ADMIN", "TEACHER"}
        else UserRoleEnum.USER
    )
    return await AnalysisService.get_analysis(
        db, attempt_id=attempt_id, user_id=current_user.id, role=role
    )


# ─────────────────────────────────────────────────────────────────────
# Admin endpoints  →  /ielts/reading/admin/...
# ─────────────────────────────────────────────────────────────────────
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.post(
    "/admin/tests",
    response_model=ReadingTestOut,
<<<<<<< HEAD
    summary="[ADMIN] Create new reading test (manual)",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def create_test(
    payload: ReadingTestCreate,
    db: AsyncSession = Depends(get_db),
):
    return await ReadingTestService.create_test(db, payload)


@router.post(
    "/admin/tests/import",
    response_model=ReadingTestOut,
    summary="[ADMIN] Import test from JSON (external API format)",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def import_test(
    payload: JsonTestImport,
    db: AsyncSession = Depends(get_db),
):
    return await ReadingTestService.import_from_json(db, payload)


@router.get(
    "/admin/tests/{test_id}",
    response_model=ReadingTestWithAnswersOut,
    summary="[ADMIN] Get test with correct answers",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def admin_get_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
):
    test = await ReadingTestService.get_test(db, test_id)
    if not test:
        raise HTTPException(404, "Test not found")
    return test
=======
    status_code=status.HTTP_201_CREATED,
    summary="[Admin | Teacher] Create a test",
    description=(
        "Creates a complete reading test — including all parts, question groups, "
        "sub-questions, and answer options — in a single database transaction.\n\n"
        "Set `is_free=true` to make the test visible to FREE-tier users. "
        "Populate `question_types` with every question type present in the test; "
        "this array is used for filtering on the list endpoint.\n\n"
        "**Requires ADMIN or TEACHER role.**"
    ),
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        201: {"description": "Test created successfully."},
        **_400,
        **_401,
        **_403,
        **_422,
    },
)
async def create_test(payload: ReadingTestCreate, db: AsyncSession = Depends(get_db)):
    try:
        return await ReadingTestService.create_test(db, payload)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.delete(
    "/admin/tests/{test_id}",
    response_model=SuccessResponse,
<<<<<<< HEAD
    summary="[ADMIN] Soft-delete test",
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def delete_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
):
    await ReadingTestService.delete_test(db, test_id)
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
    await ReadingTestService.set_correct_answer(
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
    await ReadingTestService.set_option_correct(db, option_id, payload.is_correct)
    return SuccessResponse(message="Option updated")


# ══════════════════════════════════════════════════════════════════════
# Admin (ADMIN role) — All attempts
# ══════════════════════════════════════════════════════════════════════
=======
    summary="[Admin] Soft-delete a test",
    description=(
        "Marks a test as inactive (`is_active=false`). "
        "The record is retained in the database and can be restored manually.\n\n"
        "**Requires ADMIN role.**"
    ),
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Test deactivated successfully."},
        **_400,
        **_401,
        **_403,
        **_404,
    },
)
async def delete_test(test_id: str, db: AsyncSession = Depends(get_db)):
    try:
        await ReadingTestService.delete_test(db, test_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
    return SuccessResponse(message="Test deactivated successfully.")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/admin/attempts",
    response_model=List[AttemptHistoryOut],
<<<<<<< HEAD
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
=======
    summary="[Admin | Teacher] List all attempts",
    description=(
        "Returns a paginated list of attempts across all users, ordered by most recent first. "
        "Optionally filter by a specific `user_id`.\n\n"
        "**Requires ADMIN or TEACHER role.**"
    ),
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Paginated attempt list returned successfully."},
        **_401,
        **_403,
    },
)
async def all_attempts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user_id: Optional[UUID] = Query(None, description="Filter attempts by user ID."),
    db: AsyncSession = Depends(get_db),
):
    return await AttemptService.all_history(
        db, filter_user_id=user_id, skip=skip, limit=limit
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/admin/attempts/{attempt_id}/analysis",
    response_model=AttemptAnalysisOut,
<<<<<<< HEAD
    summary="[ADMIN] Detailed analysis for any attempt",
    dependencies=[Depends(require_roles("ADMIN"))],
=======
    summary="[Admin | Teacher] Get any attempt's analysis",
    description=(
        "Returns the full analysis for any user's attempt by ID. "
        "No ownership check is applied.\n\n"
        "**Requires ADMIN or TEACHER role.**"
    ),
    dependencies=[Depends(require_roles("ADMIN"))],
    responses={
        200: {"description": "Analysis returned successfully."},
        **_400,
        **_401,
        **_403,
        **_404,
    },
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
async def admin_get_analysis(
    attempt_id: int,
    db: AsyncSession = Depends(get_db),
):
<<<<<<< HEAD
    return await AnalysisService.admin_get_analysis(db, attempt_id)
=======
    return await AnalysisService.get_analysis(
        db,
        attempt_id=attempt_id,
        user_id=UUID(int=0),  # placeholder — privileged path, ownership is not checked
        role=UserRoleEnum.ADMIN,
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
