import uuid
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.exam.models import (
    Exam,
    ExamRegistration,
    ExamStatus,
    RegistrationStatus,
    generate_exam_id,
)
from app.modules.exam.schemas import (
    ExamCreate,
    ExamUpdate,
    ExamRegistrationCreate,
)
from app.modules.email_templates.templates import (
    exam_registration_html,
    get_account_setup_email_html,
)
from app.core.email import send_email
from app.core.config import settings


# =====================================================
# 📝 EXAM SERVICE
# =====================================================


async def create_exam(
    db: AsyncSession, exam_data: ExamCreate, user_id: uuid.UUID
) -> Exam:
    exam = Exam(
        **exam_data.model_dump(),
        created_by_id=user_id,
    )
    db.add(exam)
    await db.commit()
    await db.refresh(exam)
    return exam


async def get_exam(db: AsyncSession, exam_id: uuid.UUID) -> Exam | None:
    result = await db.execute(
        select(Exam).options(selectinload(Exam.registrations)).where(Exam.id == exam_id)
    )
    return result.scalar_one_or_none()


async def get_exams(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    status: str | None = None,
) -> list[Exam]:
    query = select(Exam).options(selectinload(Exam.registrations))
    if status:
        query = query.where(Exam.status == status)
    query = query.offset(skip).limit(limit).order_by(Exam.exam_date)
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_exam(
    db: AsyncSession, exam_id: uuid.UUID, exam_data: ExamUpdate
) -> Exam | None:
    exam = await get_exam(db, exam_id)
    if not exam:
        return None

    update_data = exam_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(exam, field, value)

    await db.commit()
    await db.refresh(exam)
    return exam


async def delete_exam(db: AsyncSession, exam_id: uuid.UUID) -> bool:
    exam = await get_exam(db, exam_id)
    if not exam:
        return False
    await db.delete(exam)
    await db.commit()
    return True


# =====================================================
# 📋 REGISTRATION SERVICE
# =====================================================


async def register_for_exam(
    db: AsyncSession, registration_data: ExamRegistrationCreate
) -> ExamRegistration:
    exam = await get_exam(db, registration_data.exam_id)
    if not exam:
        raise ValueError("Exam not found")

    if exam.status != ExamStatus.UPCOMING:
        raise ValueError("Exam is not available for registration")

    # use COUNT(*) for efficiency instead of loading all rows
    if exam.max_participants:
        count_result = await db.execute(
            select(func.count())
            .select_from(ExamRegistration)
            .where(
                ExamRegistration.exam_id == exam.id,
                ExamRegistration.status == RegistrationStatus.CONFIRMED,
            )
        )
        registrations_count = count_result.scalar()
        if registrations_count >= exam.max_participants:
            raise ValueError("Exam is full")

    # prevent duplicate registration for the same email + exam
    existing = await db.execute(
        select(ExamRegistration).where(
            ExamRegistration.exam_id == exam.id,
            ExamRegistration.email == str(registration_data.email).lower(),
            ExamRegistration.status != RegistrationStatus.CANCELLED,
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("This email is already registered for this exam")

    unique_id = generate_exam_id(registration_data.gender, registration_data.birth_date)

    registration = ExamRegistration(
        exam_id=registration_data.exam_id,
        full_name=registration_data.full_name,
        gender=registration_data.gender,
        birth_date=registration_data.birth_date,
        email=str(registration_data.email).lower(),
        phone=registration_data.phone,
        unique_id=unique_id,
        is_free=False,
        amount_paid=exam.price or 0.0,
    )

    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    # email send errors should not roll back the registration
    try:
        await send_registration_email(registration, exam)
    except Exception:
        pass

    # Auto‑create a linked User and send a password‑setup email
    try:
        await _auto_create_user_for_registration(db, registration)
    except Exception as exc:
        import logging as _logging

        _logging.getLogger(__name__).warning(
            "Auto user creation failed for registration %s: %s", registration.id, exc
        )


async def _auto_create_user_for_registration(
    db: AsyncSession, registration: ExamRegistration
) -> None:
    """Create a User if not existent and send account‑setup email."""
    from app.modules.auth.models import User, AccountSetupToken
    from datetime import datetime, timezone, timedelta
    from sqlalchemy import select
    from app.core.email import send_email, get_account_setup_email_html
    from app.core.config import settings

    # Check if a user with this email already exists
    result = await db.execute(select(User).where(User.email == registration.email))
    user = result.scalar_one_or_none()
    if not user:
        # Create minimal user record
        user = User(
            email=registration.email,
            full_name=registration.full_name,
            is_active=True,
            is_verified=False,
        )
        db.add(user)
        await db.flush()  # get user.id
    # Generate a one‑time setup token
    token = AccountSetupToken.generate_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    acctoken = AccountSetupToken(
        user_id=user.id,
        token=token,
        expires_at=expires_at,
        is_used=False,
    )
    db.add(acctoken)
    await db.commit()
    # Build front‑end link for password setup
    setup_link = f"{settings.FRONTEND_URL}/account-setup?token={token}"
    # Send email to the registrant
    html_body = get_account_setup_email_html(
        setup_link,
        registration.full_name,
        registration.unique_id,
    )
    await send_email(registration.email, "Set up your Lexis account", html_body)
    return None

    return registration


async def verify_exam_id(db: AsyncSession, unique_id: str) -> ExamRegistration | None:
    result = await db.execute(
        select(ExamRegistration)
        .options(selectinload(ExamRegistration.exam))
        .where(ExamRegistration.unique_id == unique_id)
    )
    return result.scalar_one_or_none()


async def get_registration(
    db: AsyncSession, registration_id: uuid.UUID
) -> ExamRegistration | None:
    result = await db.execute(
        select(ExamRegistration)
        .options(selectinload(ExamRegistration.exam))
        .where(ExamRegistration.id == registration_id)
    )
    return result.scalar_one_or_none()


async def get_exam_registrations(
    db: AsyncSession, exam_id: uuid.UUID, skip: int = 0, limit: int = 100
) -> list[ExamRegistration]:
    result = await db.execute(
        select(ExamRegistration)
        .options(selectinload(ExamRegistration.exam))
        .where(ExamRegistration.exam_id == exam_id)
        .offset(skip)
        .limit(limit)
        .order_by(ExamRegistration.registered_at)
    )
    return list(result.scalars().all())


async def mark_attendance(db: AsyncSession, unique_id: str) -> ExamRegistration | None:
    registration = await verify_exam_id(db, unique_id)
    if not registration:
        return None

    # skip if attendance was already marked
    if registration.status == RegistrationStatus.ATTENDED:
        return registration

    # cannot mark attendance for a cancelled registration
    if registration.status == RegistrationStatus.CANCELLED:
        return None

    registration.status = RegistrationStatus.ATTENDED
    registration.attended_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(registration)
    return registration


# =====================================================
# 📧 EMAIL SERVICE
# =====================================================


async def send_registration_email(registration: ExamRegistration, exam: Exam) -> None:
    subject = f"Exam Registration Confirmation - {exam.title}"

    exam_date = exam.exam_date.strftime("%Y-%m-%d")
    exam_time = exam.start_time.strftime("%H:%M")

    html_body = exam_registration_html(
        registration.full_name, exam.title, exam_date, exam_time, exam.location
    )

    await send_email(registration.email, subject, html_body)


async def send_exam_reminder(db: AsyncSession, exam_id: uuid.UUID) -> int:
    exam = await get_exam(db, exam_id)
    if not exam:
        return 0

    registrations = await get_exam_registrations(db, exam_id)

    sent_count = 0
    for registration in registrations:
        if registration.status == RegistrationStatus.CONFIRMED:
            try:
                await send_registration_email(registration, exam)
                sent_count += 1
            except Exception:
                pass  # a single email failure should not stop the remaining reminders

    return sent_count


# =====================================================
# 👤 AUTO USER CREATION FOR EXAM REGISTRATIONS
# =====================================================


async def _auto_create_user_for_registration(
    db: AsyncSession, registration: "ExamRegistration"
) -> None:
    """
    When a new ExamRegistration is created, automatically create a User account
    (if one doesn't already exist for that email), then send an account-setup
    email so the user can pick a username and password.

    No email-verification link is sent — the setup link serves that purpose.
    """
    from app.modules.auth.models import (
        User,
        Role,
        UserStatus,
        AuthProvider,
        SocialAccount,
    )
    from app.modules.auth.service import AuthService

    email = registration.email.lower()

    # Check if a user with this email already exists
    existing = await db.execute(select(User).where(User.email == email))
    user = existing.scalar_one_or_none()

    if user is None:
        # Create a minimal user — no password, not verified yet
        import secrets as _secrets

        # Generate a unique username from full_name
        base = registration.full_name.lower().replace(" ", "_")[:20]
        while True:
            candidate = f"{base}_{_secrets.randbelow(10000)}"
            taken = await db.execute(select(User.id).where(User.username == candidate))
            if not taken.scalar_one_or_none():
                break

        user = User(
            full_name=registration.full_name,
            email=email,
            username=candidate,
            is_active=True,
            is_verified=False,  # will be set True after account setup
            status=UserStatus.ACTIVE,
        )
        db.add(user)
        await db.flush()

        # Attach default USER role
        role_res = await db.execute(select(Role).where(Role.name == "USER"))
        role = role_res.scalar_one_or_none()
        if not role:
            role = Role(name="USER", description="Default user role")
            db.add(role)
            await db.flush()
        if role not in user.roles:
            user.roles.append(role)

    # Always generate a fresh setup token and (re-)send the setup email
    from app.modules.auth.models import AccountSetupToken
    from sqlalchemy import delete as _delete
    from datetime import timedelta, timezone, datetime as _dt

    await db.execute(
        _delete(AccountSetupToken).where(AccountSetupToken.user_id == user.id)
    )

    token = AccountSetupToken(
        user_id=user.id,
        token=AccountSetupToken.generate_token(),
        expires_at=_dt.now(timezone.utc) + timedelta(days=7),
    )
    db.add(token)
    await db.commit()

    setup_link = f"{settings.FRONTEND_URL}/account-setup?token={token.token}"
    html = get_account_setup_email_html(
        setup_link=setup_link,
        full_name=registration.full_name,
        unique_id=registration.unique_id,
    )
    await send_email(
        to=email,
        subject="Set up your Lexis account",
        body=html,
    )
