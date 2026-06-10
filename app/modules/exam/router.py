# app/modules/exam/router.py

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.exam.service import (
    create_exam,
    get_exam,
    get_exams,
    update_exam,
    delete_exam,
    register_for_exam,
    verify_exam_id,
    get_exam_registrations,
    mark_attendance,
    send_exam_reminder,
)
from app.modules.exam.schemas import (
    ExamCreate,
    ExamUpdate,
    ExamResponse,
    ExamRegistrationCreate,
    ExamRegistrationResponse,
    ExamRegistrationDetail,
    ExamRegistrationVerify,
    ExamVerifyResponse,
)

router = APIRouter(prefix="/exams", tags=["Exams"])

# ── doc helpers ───────────────────────────────────────────────────────
_400 = {400: {"description": "Bad request."}}
_401 = {401: {"description": "Not authenticated."}}
_403 = {403: {"description": "Forbidden — admin role required."}}
_404 = {404: {"description": "Not found."}}
_422 = {422: {"description": "Validation error."}}

_admin_deps = [Depends(require_roles("ADMIN"))]


# ── Internal helpers ──────────────────────────────────────────────────

def _exam_response(exam, registrations_count: int | None = None) -> ExamResponse:
    """Build ExamResponse safely from ORM object."""
    count = registrations_count if registrations_count is not None else (
        len(exam.registrations) if exam.registrations else 0
    )
    return ExamResponse(
        id=exam.id,
        title=exam.title,
        description=exam.description,
        exam_date=exam.exam_date,
        start_time=exam.start_time,
        end_time=exam.end_time,
        duration_minutes=exam.duration_minutes,
        max_participants=exam.max_participants,
        location=exam.location,
        instructions=exam.instructions,
        status=exam.status,
        created_by_id=exam.created_by_id,
        created_at=exam.created_at,
        updated_at=exam.updated_at,
        registrations_count=count,
    )


def _reg_response(registration, exam_title: str | None = None) -> ExamRegistrationResponse:
    """Build ExamRegistrationResponse safely from ORM object."""
    return ExamRegistrationResponse(
        id=registration.id,
        exam_id=registration.exam_id,
        full_name=registration.full_name,
        gender=registration.gender,
        birth_date=registration.birth_date,
        unique_id=registration.unique_id,
        email=registration.email,
        phone=registration.phone,
        status=registration.status,
        registered_at=registration.registered_at,
        attended_at=registration.attended_at,
        exam_title=exam_title or (registration.exam.title if registration.exam else None),
    )


class ReminderOut(BaseModel):
    sent_count: int
    message: str


# ══════════════════════════════════════════════════════════════════════
# PUBLIC ENDPOINTS
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "",
    response_model=list[ExamResponse],
    summary="List exams",
    description="Returns a paginated list of exams. Optionally filter by status.",
    responses={200: {"description": "Exam list returned successfully."}},
)
async def list_exams(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: str | None = Query(None, description="Filter by exam status"),
    db: AsyncSession = Depends(get_db),
):
    exams = await get_exams(db, skip, limit, status)
    return [_exam_response(e) for e in exams]


@router.get(
    "/{exam_id}",
    response_model=ExamResponse,
    summary="Get exam details",
    responses={
        200: {"description": "Exam returned successfully."},
        **_404,
    },
)
async def get_exam_details(
    exam_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    exam = await get_exam(db, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    return _exam_response(exam)


# ══════════════════════════════════════════════════════════════════════
# REGISTRATIONS — Public
# ══════════════════════════════════════════════════════════════════════


@router.post(
    "/{exam_id}/registrations",
    response_model=ExamRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register for an exam",
    description="Submits a registration for the specified exam. Returns a unique registration ID on success.",
    responses={
        201: {"description": "Registration created successfully."},
        **_400,
        **_404,
        **_422,
    },
)
async def register_for_exam_endpoint(
    exam_id: uuid.UUID,
    registration_data: ExamRegistrationCreate,
    db: AsyncSession = Depends(get_db),
):
    # Inject the path-level exam_id into the payload so the service receives it
    registration_data = registration_data.model_copy(update={"exam_id": exam_id})
    try:
        registration = await register_for_exam(db, registration_data)
        return _reg_response(registration)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/registrations/verify",
    response_model=ExamVerifyResponse,
    summary="Verify exam access by unique registration ID",
    description="Checks whether the given `unique_id` corresponds to a valid, non-cancelled registration.",
    responses={
        200: {"description": "Verification result returned (valid or invalid)."},
        **_400,
        **_422,
    },
)
async def verify_exam_access(
    payload: ExamRegistrationVerify,
    db: AsyncSession = Depends(get_db),
):
    registration = await verify_exam_id(db, payload.unique_id)
    if not registration:
        return ExamVerifyResponse(valid=False, message="Invalid exam ID")
    if registration.status == "cancelled":
        return ExamVerifyResponse(valid=False, message="Registration is cancelled")
    return ExamVerifyResponse(
        valid=True,
        message="Access granted",
        registration=_reg_response(registration),
        exam=_exam_response(registration.exam, registrations_count=0) if registration.exam else None,
    )


# ══════════════════════════════════════════════════════════════════════
# ADMIN — Exam CRUD
# ══════════════════════════════════════════════════════════════════════


@router.post(
    "/admin",
    response_model=ExamResponse,
    status_code=status.HTTP_201_CREATED,
    summary="[Admin] Create an exam",
    description="Creates a new exam. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        201: {"description": "Exam created successfully."},
        **_400,
        **_401,
        **_403,
        **_422,
    },
)
async def create_exam_admin(
    exam_data: ExamCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exam = await create_exam(db, exam_data, current_user.id)
    return _exam_response(exam, registrations_count=0)


@router.patch(
    "/admin/{exam_id}",
    response_model=ExamResponse,
    summary="[Admin] Update an exam",
    description="Partially updates an exam by ID. Only provided fields are changed. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Exam updated successfully."},
        **_400,
        **_401,
        **_403,
        **_404,
        **_422,
    },
)
async def update_exam_admin(
    exam_id: uuid.UUID,
    exam_data: ExamUpdate,
    db: AsyncSession = Depends(get_db),
):
    exam = await update_exam(db, exam_id, exam_data)
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    return _exam_response(exam)


@router.delete(
    "/admin/{exam_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="[Admin] Delete an exam",
    description="Permanently deletes an exam by ID. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        204: {"description": "Exam deleted. No content returned."},
        **_401,
        **_403,
        **_404,
    },
)
async def delete_exam_admin(
    exam_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    deleted = await delete_exam(db, exam_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Exam not found")


# ══════════════════════════════════════════════════════════════════════
# ADMIN — Registrations
# ══════════════════════════════════════════════════════════════════════


@router.get(
    "/admin/{exam_id}/registrations",
    response_model=list[ExamRegistrationDetail],
    summary="[Admin] List registrations for an exam",
    description="Returns all registrations for the given exam. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Registration list returned successfully."},
        **_401,
        **_403,
        **_404,
    },
)
async def get_exam_registrations_admin(
    exam_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    registrations = await get_exam_registrations(db, exam_id, skip, limit)
    return [
        ExamRegistrationDetail(
            **_reg_response(reg).model_dump(),
            exam=_exam_response(reg.exam, registrations_count=0) if reg.exam else None,
        )
        for reg in registrations
    ]


@router.post(
    "/admin/registrations/{unique_id}/attendance",
    response_model=ExamRegistrationResponse,
    summary="[Admin] Mark attendance by unique registration ID",
    description="Marks the registration as attended and records the attendance timestamp. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Attendance marked successfully."},
        **_401,
        **_403,
        **_404,
    },
)
async def mark_attendance_admin(
    unique_id: str,
    db: AsyncSession = Depends(get_db),
):
    registration = await mark_attendance(db, unique_id)
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")
    return _reg_response(registration)


# ══════════════════════════════════════════════════════════════════════
# ADMIN — Reminders
# ══════════════════════════════════════════════════════════════════════


@router.post(
    "/admin/{exam_id}/reminders",
    response_model=ReminderOut,
    summary="[Admin] Send reminder emails to registered participants",
    description="Sends a reminder email to all confirmed registrants for the given exam. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Reminder emails dispatched."},
        **_401,
        **_403,
        **_404,
    },
)
async def send_reminder_emails(
    exam_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    sent_count = await send_exam_reminder(db, exam_id)
    return ReminderOut(
        sent_count=sent_count,
        message=f"Reminder emails sent to {sent_count} registrant(s).",
    )
