<<<<<<< HEAD
# app/modules/auth/service.py
import hashlib
import hmac
=======
import hmac
import hashlib
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
import logging
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from fastapi import HTTPException, Request
<<<<<<< HEAD
from sqlalchemy import delete, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from google.oauth2 import id_token as google_id_token
from google.auth.transport import requests as google_requests

from app.core.config import settings
from app.core.email import send_email
from app.core.exceptions import (
    AlreadyExistsException,
    InvalidCredentialsException,
    NotFoundException,
)
from app.core.security import (
    create_access_token,
    hash_password,
    hash_token_sha256,
    verify_password,
    verify_token_sha256,
)
from app.modules.auth.models import (
    AccountSetupToken,
    AuthAction,
    AuthLog,
    AuthProvider,
    EmailVerificationToken,
    PasswordResetToken,
    PhoneVerification,
    Role,
    Session,
    SocialAccount,
    User,
    UserStatus,
)
from app.modules.email_templates.templates import get_email_verification_html, get_reset_email_html
from app.modules.notifications.sms_service import SmsService
from app.modules.quota.service import QuotaService
=======
from sqlalchemy import select, or_, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from app.core.config import settings
from app.core.email import get_reset_email_html, send_email
from app.core.security import create_access_token, hash_password, verify_password
from app.core.exceptions import (
    InvalidCredentialsException,
    AlreadyExistsException,
    NotFoundException,
)
from app.modules.auth.models import (
    User,
    Session,
    Role,
    SocialAccount,
    AuthProvider,
    AuthLog,
    AuthAction,
    UserStatus,
    PhoneVerification,
    PasswordResetToken,
)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

logger = logging.getLogger(__name__)


<<<<<<< HEAD
class AuthService:
    # Tuneable constants
    OTP_TTL = 300           # seconds a phone OTP is valid
    OTP_RESEND_WAIT = 60    # seconds before another OTP can be sent
    OTP_MAX_ATTEMPTS = 5
    TELEGRAM_MAX_AGE = 86_400  # seconds before Telegram auth_date is rejected
    REFERRAL_INVITER_XP = 50
    REFERRAL_INVITEE_XP = 10

    _sms = SmsService()

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # -----------------------------------------------------------------------
    # Private helpers
    # -----------------------------------------------------------------------
=======
def generate_sms_code() -> str:
    """6 xonali tasodifiy SMS kodi."""
    return str(secrets.randbelow(900000) + 100000)


class AuthService:
    OTP_TTL_SECONDS = 300  # 5 daqiqa
    RESEND_COOLDOWN = 60  # 1 daqiqa
    MAX_ATTEMPTS = 5

    def __init__(self, db: AsyncSession):
        self.db = db

    # =====================================================
    # 🧠 PRIVATE HELPERS
    # =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

<<<<<<< HEAD
    def _aware(self, dt: datetime) -> datetime:
        """Ensure a datetime is timezone-aware (UTC)."""
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    def _level_for_xp(self, xp: int) -> int:
        return max(1, xp // 100 + 1)

    @staticmethod
    def _normalize_phone(raw: str) -> str:
        return raw.replace(" ", "").replace("+", "").replace("-", "")

    # --- token / hash helpers -----------------------------------------------

    @staticmethod
    def _hash_refresh_token(value: str) -> str:
        return hash_token_sha256(value)

    @staticmethod
    def _verify_refresh_token(value: str, hashed: str) -> bool:
        if len(hashed) == 64:
            return verify_token_sha256(value, hashed)

        # Keep existing bcrypt-backed sessions valid until they rotate.
=======
    def _hash(self, value: str) -> str:
        return bcrypt.hashpw(value.encode(), bcrypt.gensalt()).decode()

    def _verify_hash(self, value: str, hashed: str) -> bool:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        try:
            return bcrypt.checkpw(value.encode(), hashed.encode())
        except Exception:
            return False

<<<<<<< HEAD
    @staticmethod
    def _hash_sha256(value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()

    @staticmethod
    def _verify_sha256(value: str, hashed: str) -> bool:
        return hmac.compare_digest(hashlib.sha256(value.encode()).hexdigest(), hashed)

    @staticmethod
    def _make_refresh_token() -> tuple[str, str]:
        """Return (raw_token, jti).  Format: ``<jti>.<random_payload>``."""
        jti = secrets.token_urlsafe(32)
        return f"{jti}.{secrets.token_urlsafe(64)}", jti

    # --- username -----------------------------------------------------------

    async def _unique_username(self, preferred: Optional[str] = None) -> str:
        base = preferred.lower() if preferred else None
        while True:
            candidate = (
                f"{base}_{secrets.randbelow(10_000)}"
                if base
                else f"user{secrets.randbelow(10**8)}"
            )
            existing = await self.db.execute(
                select(User.id).where(User.username == candidate)
            )
            if not existing.scalar_one_or_none():
                return candidate

    async def _unique_referral_code(self) -> str:
        while True:
            candidate = secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8].upper()
            existing = await self.db.execute(
                select(User.id).where(User.referral_code == candidate)
            )
            if not existing.scalar_one_or_none():
                return candidate

    # --- roles --------------------------------------------------------------

    async def _attach_default_role(self, user: User) -> None:
        res = await self.db.execute(select(Role).where(Role.name == "USER"))
        role = res.scalar_one_or_none()
        if not role:
            role = Role(name="USER", description="Default user role")
            self.db.add(role)
            await self.db.flush()

        await self.db.refresh(user, attribute_names=["roles"])
        if role not in user.roles:
            user.roles.append(role)

    # --- auth log -----------------------------------------------------------
=======
    def _normalize_phone(self, phone: str) -> str:
        return phone.replace(" ", "").replace("+", "").replace("-", "")

    def _make_refresh_token(self) -> tuple[str, str]:
        """(refresh_token, jti) qaytaradi. Format: jti.random"""
        jti = secrets.token_urlsafe(32)
        token = f"{jti}.{secrets.token_urlsafe(64)}"
        return token, jti

    # =====================================================
    # 🏷️ UNIQUE USERNAME
    # =====================================================

    async def _generate_unique_username(self, base: Optional[str] = None) -> str:
        while True:
            if base:
                username = f"{base}_{secrets.randbelow(10000)}"
            else:
                username = f"user{secrets.randbelow(10**8)}"

            result = await self.db.execute(
                select(User.id).where(User.username == username)
            )
            if not result.scalar_one_or_none():
                return username

    # =====================================================
    # 📝 AUTH LOG
    # =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    async def _log(
        self,
        user_id: Optional[str],
        action: AuthAction,
        request: Optional[Request] = None,
        status: str = "success",
        error: Optional[str] = None,
<<<<<<< HEAD
    ) -> None:
        # begin_nested() requires an active transaction — not used here
        try:
            self.db.add(
                AuthLog(
=======
    ):
        try:
            async with self.db.begin_nested():
                log_entry = AuthLog(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                    user_id=uuid.UUID(user_id) if user_id else None,
                    action=action,
                    status=status,
                    error_message=error,
<<<<<<< HEAD
                    ip_address=request.client.host
                    if request and request.client
                    else None,
                    user_agent=request.headers.get("user-agent")
                    if request
                    else None,
                )
            )
            await self.db.flush()
        except Exception as exc:
            logger.warning("auth_log write failed: %s", exc)

    # --- session factory ----------------------------------------------------

    async def _create_session(self, user: User, request: Request) -> dict:
        access_token = create_access_token({"sub": str(user.id)})
        raw_refresh, jti = self._make_refresh_token()

        now = self._now()
        self.db.add(
            Session(
                user_id=user.id,
                refresh_token_jti=jti,
                refresh_token_hash=self._hash_refresh_token(raw_refresh),
                expires_at=now + timedelta(days=settings.REFRESH_TOKEN_DAYS),
                last_used_at=now,  # set last_used_at on creation to avoid NULL on fresh sessions
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
        )
        user.last_login_at = self._now()
        await self.db.commit()

        return {
            "access_token": access_token,
            "refresh_token": raw_refresh,
=======
                    ip_address=(
                        request.client.host if request and request.client else None
                    ),
                    user_agent=(request.headers.get("user-agent") if request else None),
                )
                self.db.add(log_entry)
        except Exception as e:
            logger.warning("Auth log yozib bo'lmadi: %s", e)

    # =====================================================
    # 👑 DEFAULT ROLE
    # =====================================================

    async def _attach_default_role(self, user: User) -> None:
        result = await self.db.execute(select(Role).where(Role.name == "USER"))
        role = result.scalar_one_or_none()

        if not role:
            role = Role(name="USER", description="Default foydalanuvchi roli")
            self.db.add(role)
            await self.db.flush()

        # async context da lazy load bo'lmaydi — refresh kerak
        await self.db.refresh(user, attribute_names=["roles"])

        if role not in user.roles:
            user.roles.append(role)

    # =====================================================
    # 🔐 CREATE SESSION
    # =====================================================

    async def _create_session(self, user: User, request: Request) -> dict:
        access = create_access_token({"sub": str(user.id)})
        refresh, jti = self._make_refresh_token()

        session = Session(
            user_id=user.id,
            refresh_token_jti=jti,
            refresh_token_hash=self._hash(refresh),
            expires_at=self._now() + timedelta(days=settings.REFRESH_TOKEN_DAYS),
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        self.db.add(session)
        user.last_login_at = self._now()

        await self._log(str(user.id), AuthAction.LOGIN, request)
        await self.db.commit()

        return {
            "access_token": access,
            "refresh_token": refresh,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_MINUTES * 60,
        }

<<<<<<< HEAD
    # =======================================================================
    # Register
    # =======================================================================
=======
    # =====================================================
    # 📝 REGISTER
    # =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    async def register(
        self,
        full_name: str,
<<<<<<< HEAD
        password: str,
        request: Request,
        username: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        referral_code: Optional[str] = None,
    ) -> dict:
=======
        username: Optional[str],
        email: Optional[str],
        phone: Optional[str],
        password: str,
        request: Request,
    ) -> dict:
        # Mavjud foydalanuvchi tekshiruvi
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        conditions = []
        if username:
            conditions.append(User.username == username.lower())
        if email:
            conditions.append(User.email == email.lower())
        if phone:
            conditions.append(User.phone == self._normalize_phone(phone))

        if conditions:
<<<<<<< HEAD
            dup = await self.db.execute(select(User.id).where(or_(*conditions)))
            if dup.scalar_one_or_none():
                raise AlreadyExistsException(
                    "An account with that email, phone, or username already exists."
                )

        referrer = None
        if referral_code:
            ref_res = await self.db.execute(
                select(User).where(User.referral_code == referral_code.upper())
            )
            referrer = ref_res.scalar_one_or_none()
            if not referrer:
                raise HTTPException(400, "Referral code is invalid.")
=======
            result = await self.db.execute(select(User).where(or_(*conditions)))
            if result.scalar_one_or_none():
                raise AlreadyExistsException("Foydalanuvchi")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        user = User(
            full_name=full_name,
            username=username.lower() if username else None,
            email=email.lower() if email else None,
            phone=self._normalize_phone(phone) if phone else None,
            password_hash=hash_password(password),
<<<<<<< HEAD
            subscription_tier="FREE",
            xp=self.REFERRAL_INVITEE_XP if referrer else 0,
            level=1,
            streak=0,
            referral_code=await self._unique_referral_code(),
            referred_by_id=referrer.id if referrer else None,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            status=UserStatus.ACTIVE,
            is_active=True,
        )
        self.db.add(user)
        await self.db.flush()
<<<<<<< HEAD
        user.level = self._level_for_xp(user.xp)
        if referrer:
            referrer.xp = (referrer.xp or 0) + self.REFERRAL_INVITER_XP
            referrer.level = self._level_for_xp(referrer.xp)
        await self._attach_default_role(user)
        await self.db.commit()

        await QuotaService.get_or_create(self.db, user.id, user.subscription_tier)

        if user.email:
            await self._send_email_verification(user)

        await self._log(str(user.id), AuthAction.REGISTER, request)
        return await self._create_session(user, request)

    # =======================================================================
    # Login
    # =======================================================================

    async def login(self, identifier: str, password: str, request: Request) -> dict:
        normalized = self._normalize_phone(identifier)

        res = await self.db.execute(
=======

        await self._attach_default_role(user)
        await self._log(str(user.id), AuthAction.REGISTER, request)
        await self.db.commit()

        return await self._create_session(user, request)

    # =====================================================
    # 🔐 LOGIN
    # =====================================================

    async def login(
        self,
        identifier: str,
        password: str,
        request: Request,
    ) -> dict:
        normalized = self._normalize_phone(identifier)

        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(User)
            .options(selectinload(User.roles))
            .where(
                or_(
                    User.username == identifier.lower(),
                    User.email == identifier.lower(),
                    User.phone == normalized,
                )
            )
        )
<<<<<<< HEAD
        user = res.unique().scalar_one_or_none()

        if not user or not user.password_hash:
            await self._log(None, AuthAction.LOGIN, request, "failed", "user not found")
            raise InvalidCredentialsException()

        if user.status == UserStatus.BLOCKED:
            await self._log(str(user.id), AuthAction.LOGIN, request, "failed", "blocked")
            raise HTTPException(403, "Account is blocked.")

        if not user.is_active:
            await self._log(str(user.id), AuthAction.LOGIN, request, "failed", "inactive")
            raise HTTPException(403, "Account is inactive.")

        valid, needs_rehash = verify_password(password, user.password_hash)
        if not valid:
            await self._log(str(user.id), AuthAction.LOGIN, request, "failed", "bad password")
=======
        user = result.unique().scalar_one_or_none()

        if not user or not user.password_hash:
            await self._log(
                None, AuthAction.LOGIN, request, "failed", "Noto'g'ri login"
            )
            raise InvalidCredentialsException()

        is_valid, needs_rehash = verify_password(password, user.password_hash)
        if not is_valid:
            await self._log(
                str(user.id), AuthAction.LOGIN, request, "failed", "Noto'g'ri parol"
            )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            raise InvalidCredentialsException()

        if needs_rehash:
            user.password_hash = hash_password(password)

<<<<<<< HEAD
        return await self._create_session(user, request)

    # =======================================================================
    # Refresh
    # =======================================================================

    async def refresh(self, raw_token: str, request: Optional[Request] = None) -> dict:
        try:
            jti, _ = raw_token.split(".", 1)
        except ValueError:
            raise HTTPException(401, "Malformed refresh token.")

        res = await self.db.execute(
=======
        if user.status == UserStatus.BLOCKED:
            await self._log(
                str(user.id), AuthAction.LOGIN, request, "failed", "Bloklangan"
            )
            raise HTTPException(403, "Foydalanuvchi bloklangan")

        if not user.is_active:
            await self._log(
                str(user.id), AuthAction.LOGIN, request, "failed", "Faol emas"
            )
            raise HTTPException(403, "Foydalanuvchi faol emas")

        return await self._create_session(user, request)

    # =====================================================
    # 🔄 REFRESH TOKEN
    # =====================================================

    async def refresh(
        self,
        refresh_token: str,
        request: Optional[Request] = None,
    ) -> dict:
        try:
            jti, _ = refresh_token.split(".", 1)
        except ValueError:
            raise HTTPException(401, "Token formati noto'g'ri")

        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(Session).where(
                Session.refresh_token_jti == jti,
                Session.is_revoked == False,
                Session.expires_at > self._now(),
            )
        )
<<<<<<< HEAD
        session = res.scalar_one_or_none()

        if not session or not self._verify_refresh_token(raw_token, session.refresh_token_hash):
            raise HTTPException(401, "Refresh token is invalid or has expired.")

        # update last_used_at on the old session before rotating
        session.last_used_at = self._now()
        # Rotate: revoke old, issue new
        session.is_revoked = True
        new_raw, new_jti = self._make_refresh_token()
        self.db.add(
            Session(
                user_id=session.user_id,
                refresh_token_jti=new_jti,
                refresh_token_hash=self._hash_refresh_token(new_raw),
                expires_at=self._now() + timedelta(days=settings.REFRESH_TOKEN_DAYS),
                ip_address=request.client.host if request and request.client else None,
                user_agent=request.headers.get("user-agent") if request else None,
            )
        )
=======
        session = result.scalar_one_or_none()

        if not session or not self._verify_hash(
            refresh_token, session.refresh_token_hash
        ):
            raise HTTPException(401, "Refresh token yaroqsiz")

        # Eski sessiyani o'chirish (token rotation)
        session.is_revoked = True

        new_refresh, new_jti = self._make_refresh_token()
        new_session = Session(
            user_id=session.user_id,
            refresh_token_jti=new_jti,
            refresh_token_hash=self._hash(new_refresh),
            expires_at=self._now() + timedelta(days=settings.REFRESH_TOKEN_DAYS),
            ip_address=request.client.host if request and request.client else None,
            user_agent=request.headers.get("user-agent") if request else None,
        )
        self.db.add(new_session)

        access = create_access_token({"sub": str(session.user_id)})
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self._log(str(session.user_id), AuthAction.REFRESH, request)
        await self.db.commit()

        return {
<<<<<<< HEAD
            "access_token": create_access_token({"sub": str(session.user_id)}),
            "refresh_token": new_raw,
=======
            "access_token": access,
            "refresh_token": new_refresh,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_MINUTES * 60,
        }

<<<<<<< HEAD
    # =======================================================================
    # Logout
    # =======================================================================

    async def logout(self, raw_token: str) -> dict:
        try:
            jti, _ = raw_token.split(".", 1)
        except ValueError:
            raise HTTPException(401, "Malformed refresh token.")

        res = await self.db.execute(
=======
    # =====================================================
    # 🚪 LOGOUT
    # =====================================================

    async def logout(self, refresh_token: str) -> dict:
        try:
            jti, _ = refresh_token.split(".", 1)
        except ValueError:
            raise HTTPException(401, "Token formati noto'g'ri")

        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(Session).where(
                Session.refresh_token_jti == jti,
                Session.is_revoked == False,
            )
        )
<<<<<<< HEAD
        session = res.scalar_one_or_none()
        if session and self._verify_refresh_token(raw_token, session.refresh_token_hash):
=======
        session = result.scalar_one_or_none()

        if session and self._verify_hash(refresh_token, session.refresh_token_hash):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            session.is_revoked = True
            await self._log(str(session.user_id), AuthAction.LOGOUT)
            await self.db.commit()

<<<<<<< HEAD
        return {"success": True, "message": "Logged out successfully."}
=======
        return {"success": True, "message": "Tizimdan chiqildi"}
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    async def logout_all(self, user: User) -> dict:
        await self.db.execute(
            update(Session).where(Session.user_id == user.id).values(is_revoked=True)
        )
        await self.db.commit()
<<<<<<< HEAD
        return {"success": True, "message": "All sessions have been revoked."}

    # =======================================================================
    # Sessions  (single source of truth — used by both auth & users routes)
    # =======================================================================

    async def get_sessions(self, user: User, active_only: bool = True) -> list:
        """Return sessions for *user*.

        Args:
            active_only: When True (default) returns only non-revoked,
                         non-expired sessions — matching what the /devices
                         endpoint shows.  Pass False to get the full history.
        """
        q = select(Session).where(Session.user_id == user.id)
        if active_only:
            q = q.where(
                Session.is_revoked == False,
                Session.expires_at > self._now(),
            )
        q = q.order_by(Session.created_at.desc())
        res = await self.db.execute(q)
        return res.scalars().all()

    async def revoke_session(self, user: User, session_id: str) -> dict:
        try:
            sid = uuid.UUID(session_id)
        except ValueError:
            raise HTTPException(400, "Invalid session ID.")

        res = await self.db.execute(
            select(Session).where(Session.id == sid, Session.user_id == user.id)
        )
        session = res.scalar_one_or_none()
        if not session:
            raise NotFoundException("Session not found.")

        session.is_revoked = True
        await self.db.commit()
        return {"success": True, "message": "Session revoked."}

    async def revoke_other_sessions(self, user: User, current_session_id: str) -> dict:
        """Revoke every active session *except* the caller's current one."""
        try:
            current_sid = uuid.UUID(current_session_id)
        except ValueError:
            raise HTTPException(400, "Invalid session ID.")

        await self.db.execute(
            update(Session)
            .where(
                Session.user_id == user.id,
                Session.id != current_sid,
            )
            .values(is_revoked=True)
        )
        await self.db.commit()
        return {"success": True, "message": "All other sessions revoked."}

    # =======================================================================
    # Password  (single source of truth — used by both auth & users routes)
    # =======================================================================
=======
        return {"success": True, "message": "Barcha sessiyalar bekor qilindi"}

    # =====================================================
    # 👤 ME
    # =====================================================

    async def me(self, user_id: uuid.UUID) -> dict:  # ✅ str → uuid.UUID
        result = await self.db.execute(
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id)  # ✅ UUID object, string emas
        )
        user = result.unique().scalar_one_or_none()

        if not user:
            raise NotFoundException("Foydalanuvchi")

        # Aktiv obuna bormi tekshirish
        try:
            from app.modules.billing.models import Subscription

            sub_result = await self.db.execute(
                select(Subscription).where(
                    Subscription.user_id == user.id,
                    Subscription.is_active == True,
                    Subscription.end_date > self._now(),
                )
            )
            has_active_subscription = sub_result.scalar_one_or_none() is not None
        except Exception:
            has_active_subscription = False

        return {
            "id": user.id,
            "public_id": user.public_id,
            "full_name": user.full_name,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "phone_verified": user.phone_verified,
            "telegram_id": user.telegram_id,
            "avatar": user.avatar,
            "is_verified": user.is_verified,
            "is_active": user.is_active,
            "status": user.status.value,
            "roles": [r.name for r in user.roles],
            "meta": user.meta,
            "has_active_subscription": has_active_subscription,
        }

    # =====================================================
    # 📱 SESSION MANAGEMENT
    # =====================================================

    async def get_sessions(self, user: User) -> list:
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user.id)
            .order_by(Session.created_at.desc())
        )
        return result.scalars().all()

    async def revoke_session(self, user: User, session_id: str) -> dict:
        result = await self.db.execute(
            select(Session).where(
                Session.id == uuid.UUID(session_id),  # ✅
                Session.user_id == user.id,  # ✅ user.id allaqachon UUID
            )
        )
        session = result.scalar_one_or_none()

        if not session:
            raise NotFoundException("Sessiya")

        session.is_revoked = True
        await self.db.commit()
        return {"success": True, "message": "Sessiya bekor qilindi"}

    # =====================================================
    # 🔑 PASSWORD MANAGEMENT
    # =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    async def set_password(self, user: User, new_password: str) -> dict:
        if user.password_hash:
            raise HTTPException(
<<<<<<< HEAD
                400, "A password is already set. Use change_password instead."
            )
        user.password_hash = hash_password(new_password)
        await self.db.commit()
        return {"success": True, "message": "Password set successfully."}

    async def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> dict:
        if not user.password_hash:
            raise HTTPException(400, "No password set. Use set_password instead.")

        # Defence-in-depth: schema validates this too, but guard at service level
        if current_password == new_password:
            raise HTTPException(400, "New password must differ from the current one.")

        valid, _ = verify_password(current_password, user.password_hash)
        if not valid:
            raise HTTPException(400, "Current password is incorrect.")

        user.password_hash = hash_password(new_password)
        # Revoke all sessions so other devices must re-login
        await self.db.execute(
            update(Session).where(Session.user_id == user.id).values(is_revoked=True)
        )
        await self._log(str(user.id), AuthAction.PASSWORD_CHANGE)
        await self.db.commit()
        return {"success": True, "message": "Password changed. Please log in again."}

    async def forgot_password(self, email: str) -> dict:
        _generic = {
            "success": True,
            "message": "If that email is registered, a reset link has been sent.",
        }
        res = await self.db.execute(select(User).where(User.email == email.lower()))
        user = res.scalar_one_or_none()
        if not user:
            return _generic

        await self.db.execute(
            delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id)
        )
=======
                400, "Parol allaqachon mavjud. change_password dan foydalaning."
            )
        user.password_hash = hash_password(new_password)
        await self.db.commit()
        return {"success": True, "message": "Parol o'rnatildi"}

    async def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> dict:
        if not user.password_hash:
            raise HTTPException(400, "Parol yo'q. set_password dan foydalaning.")

        is_valid, _ = verify_password(current_password, user.password_hash)
        if not is_valid:
            raise HTTPException(400, "Joriy parol noto'g'ri")

        user.password_hash = hash_password(new_password)
        await self._log(str(user.id), AuthAction.PASSWORD_CHANGE)
        await self.db.commit()
        return {"success": True, "message": "Parol o'zgartirildi"}

    async def forgot_password(self, email: str) -> dict:
        result = await self.db.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()

        generic = {
            "success": True,
            "message": "Agar email mavjud bo'lsa, tiklash havolasi yuborildi",
        }

        if not user:
            return generic

        # Eski tokenlarni o'chirish
        await self.db.execute(
            delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id)
        )

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        token = PasswordResetToken(
            user_id=user.id,
            token=PasswordResetToken.generate_token(),
            expires_at=self._now() + timedelta(hours=1),
        )
        self.db.add(token)
        await self.db.commit()

<<<<<<< HEAD
        link = f"{settings.FRONTEND_URL}/reset-password?token={token.token}"
        await send_email(
            to=user.email,
            subject="Reset your password",
            body=get_reset_email_html(link),
        )
        return _generic

    async def reset_password(self, token: str, new_password: str) -> dict:
        res = await self.db.execute(
=======
        reset_link = f"https://lexis.uz/reset-password?token={token.token}"
        logger.info("Parol tiklash havolasi [%s]: %s", email, reset_link)

        # TODO: Email yuborish (FastMail)
        html = get_reset_email_html(reset_link)

        await send_email(
            to=user.email,
            subject="Reset your password",
            body=html
        )
        return generic

    async def reset_password(self, token: str, new_password: str) -> dict:
        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(PasswordResetToken).where(
                PasswordResetToken.token == token,
                PasswordResetToken.is_used == False,
            )
        )
<<<<<<< HEAD
        rt = res.scalar_one_or_none()
        if not rt or rt.is_expired:
            raise HTTPException(400, "Token is invalid or has expired.")

        user_res = await self.db.execute(select(User).where(User.id == rt.user_id))
        user = user_res.scalar_one_or_none()
        if not user:
            raise NotFoundException("User not found.")

        user.password_hash = hash_password(new_password)
        rt.is_used = True
        await self.db.execute(
            update(Session).where(Session.user_id == user.id).values(is_revoked=True)
        )
        await self.db.commit()
        return {"success": True, "message": "Password reset successfully."}

    # =======================================================================
    # Email verification
    # =======================================================================

    async def _send_email_verification(self, user: User) -> None:
        await self.db.execute(
            delete(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
        )
        token_str = EmailVerificationToken.generate_token()
        self.db.add(
            EmailVerificationToken(
                user_id=user.id,
                token=token_str,
                expires_at=self._now() + timedelta(hours=24),
            )
        )
        await self.db.commit()

        link = f"{settings.FRONTEND_URL}/verify-email?token={token_str}"
        try:
            await send_email(
                to=user.email,
                subject="Verify your email address",
                body=get_email_verification_html(link),
            )
        except Exception as exc:
            logger.warning(
                "Failed to send verification email to %s: %s", user.email, exc
            )

    async def verify_email(self, token: str) -> dict:
        res = await self.db.execute(
            select(EmailVerificationToken).where(
                EmailVerificationToken.token == token,
                EmailVerificationToken.is_used == False,
            )
        )
        ev = res.scalar_one_or_none()
        if not ev or ev.is_expired:
            raise HTTPException(400, "Token is invalid or has expired.")

        user_res = await self.db.execute(select(User).where(User.id == ev.user_id))
        user = user_res.scalar_one_or_none()
        if not user:
            raise NotFoundException("User not found.")

        user.is_verified = True
        ev.is_used = True
        await self.db.commit()
        return {"success": True, "message": "Email verified successfully."}

    async def resend_verification_email(self, user: User) -> dict:
        if user.is_verified:
            raise HTTPException(400, "Email is already verified.")
        if not user.email:
            raise HTTPException(400, "No email address on this account.")

        res = await self.db.execute(
            select(EmailVerificationToken)
            .where(EmailVerificationToken.user_id == user.id)
            .order_by(EmailVerificationToken.created_at.desc())
            .limit(1)
        )
        last = res.scalar_one_or_none()
        if last:
            elapsed = (self._now() - self._aware(last.created_at)).total_seconds()
            if elapsed < 60:
                raise HTTPException(
                    429, f"Please wait {int(60 - elapsed)} seconds before retrying."
                )

        await self._send_email_verification(user)
        return {"success": True, "message": "Verification email sent."}

    # =======================================================================
    # Phone verification  (single source of truth)
    # =======================================================================

    async def send_phone_code(self, user: User, phone: str) -> dict:
        phone = self._normalize_phone(phone)

        res = await self.db.execute(
=======
        reset_token = result.scalar_one_or_none()

        if not reset_token or reset_token.is_expired:
            raise HTTPException(400, "Token yaroqsiz yoki muddati tugagan")

        user_result = await self.db.execute(
            select(User).where(User.id == reset_token.user_id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            raise NotFoundException("Foydalanuvchi")

        user.password_hash = hash_password(new_password)
        reset_token.is_used = True

        # Xavfsizlik uchun barcha sessiyalarni o'chirish
        await self.db.execute(
            update(Session).where(Session.user_id == user.id).values(is_revoked=True)
        )

        await self.db.commit()
        return {"success": True, "message": "Parol muvaffaqiyatli tiklandi"}

    # =====================================================
    # 📱 PHONE VERIFICATION
    # =====================================================

    async def send_phone_verification(self, user: User, phone: str) -> dict:
        phone = self._normalize_phone(phone)

        # Cooldown tekshiruvi
        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(PhoneVerification)
            .where(PhoneVerification.user_id == user.id)
            .order_by(PhoneVerification.created_at.desc())
            .limit(1)
        )
<<<<<<< HEAD
        last = res.scalar_one_or_none()
        if last:
            elapsed = (self._now() - self._aware(last.created_at)).total_seconds()
            if elapsed < self.OTP_RESEND_WAIT:
                raise HTTPException(
                    429,
                    f"Please wait {int(self.OTP_RESEND_WAIT - elapsed)} seconds before requesting a new code.",
                )

        # Expire any outstanding codes for this phone
=======
        last = result.scalar_one_or_none()

        if last:
            diff = (self._now() - last.created_at).total_seconds()
            if diff < self.RESEND_COOLDOWN:
                wait = int(self.RESEND_COOLDOWN - diff)
                raise HTTPException(
                    429, f"Yangi kod so'rashdan oldin {wait} soniya kuting"
                )

        # Eski kodlarni bekor qilish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self.db.execute(
            update(PhoneVerification)
            .where(
                PhoneVerification.user_id == user.id,
                PhoneVerification.phone == phone,
                PhoneVerification.is_used == False,
            )
            .values(is_used=True)
        )

<<<<<<< HEAD
        code = str(secrets.randbelow(900_000) + 100_000)
        self.db.add(
            PhoneVerification(
                user_id=user.id,
                phone=phone,
                code_hash=self._hash_sha256(code),
                expires_at=self._now() + timedelta(seconds=self.OTP_TTL),
            )
        )
        await self.db.commit()

        await self._sms.send_sms(phone, f"Your verification code: {code}")
        return {
            "success": True,
            "message": f"Code sent. It expires in {self.OTP_TTL // 60} minutes.",
=======
        code = generate_sms_code()
        verification = PhoneVerification(
            user_id=user.id,
            phone=phone,
            code_hash=self._hash(code),
            expires_at=self._now() + timedelta(seconds=self.OTP_TTL_SECONDS),
        )
        self.db.add(verification)
        await self.db.commit()

        # TODO: SMS yuborish (SMS Gateway)
        logger.info("[SMS] %s → kod: %s", phone, code)

        return {
            "success": True,
            "message": f"Kod yuborildi. {self.OTP_TTL_SECONDS // 60} daqiqa amal qiladi.",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        }

    async def verify_phone(self, user: User, phone: str, code: str) -> dict:
        phone = self._normalize_phone(phone)

<<<<<<< HEAD
        res = await self.db.execute(
=======
        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(PhoneVerification)
            .where(
                PhoneVerification.user_id == user.id,
                PhoneVerification.phone == phone,
                PhoneVerification.is_used == False,
            )
            .order_by(PhoneVerification.created_at.desc())
            .limit(1)
        )
<<<<<<< HEAD
        v = res.scalar_one_or_none()
        if not v:
            raise HTTPException(
                400, "No pending verification. Please request a new code."
            )

        if self._aware(v.expires_at) < self._now():
            v.is_used = True
            await self.db.commit()
            raise HTTPException(410, "Code has expired. Please request a new one.")

        if v.attempts >= self.OTP_MAX_ATTEMPTS:
            v.is_used = True
            await self.db.commit()
            raise HTTPException(
                429, "Too many failed attempts. Please request a new code."
            )

        if not self._verify_sha256(code, v.code_hash):
            v.attempts += 1
            remaining = self.OTP_MAX_ATTEMPTS - v.attempts
            await self.db.commit()
            raise HTTPException(400, f"Invalid code. {remaining} attempt(s) remaining.")

        v.is_used = True
        user.phone = phone
        user.phone_verified = True
        await self.db.commit()
        return {"success": True, "message": "Phone number verified."}

    # =======================================================================
    # Google OAuth
    # =======================================================================

    def _decode_google_token(self, id_token_str: str) -> dict:
        try:
            return google_id_token.verify_oauth2_token(
                id_token_str,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID,
            )
        except Exception as exc:
            logger.warning("Google token verification failed: %s", exc)
            raise HTTPException(401, "Invalid Google token.")

    async def google_auth(self, id_token_str: str, request: Request) -> dict:
        data = self._decode_google_token(id_token_str)
        provider_id = data["sub"]
        email = data.get("email", "").lower()
        new_avatar = data.get("picture")

        res = await self.db.execute(
=======
        verification = result.scalar_one_or_none()

        if not verification:
            raise HTTPException(400, "Verifikatsiya topilmadi. Qaytadan so'rang.")

        if verification.expires_at < self._now():
            verification.is_used = True
            await self.db.commit()
            raise HTTPException(410, "Kod muddati tugagan. Qaytadan so'rang.")

        if verification.attempts >= self.MAX_ATTEMPTS:
            verification.is_used = True
            await self.db.commit()
            raise HTTPException(429, "Ko'p noto'g'ri urinish. Qaytadan so'rang.")

        if not self._verify_hash(code, verification.code_hash):
            verification.attempts += 1
            await self.db.commit()
            remaining = self.MAX_ATTEMPTS - verification.attempts
            raise HTTPException(400, f"Noto'g'ri kod. {remaining} urinish qoldi.")

        verification.is_used = True
        user.phone = phone
        user.phone_verified = True
        await self.db.commit()

        return {"success": True, "message": "Telefon raqam tasdiqlandi"}

    # =====================================================
    # 🌐 GOOGLE AUTH
    # =====================================================

    def _verify_google_token(self, token: str) -> dict:
        try:
            return id_token.verify_oauth2_token(
                token,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID,
            )
        except Exception as e:
            logger.warning("Google token xato: %s", e)
            raise HTTPException(401, "Google token yaroqsiz")

    async def google_auth(self, id_token_str: str, request: Request) -> dict:
        google_data = self._verify_google_token(id_token_str)
        provider_id = google_data["sub"]
        email = google_data.get("email", "").lower()

        # Mavjud Google account tekshiruvi
        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(SocialAccount)
            .options(selectinload(SocialAccount.user).selectinload(User.roles))
            .where(
                SocialAccount.provider == AuthProvider.GOOGLE,
                SocialAccount.provider_id == provider_id,
            )
        )
<<<<<<< HEAD
        account = res.scalar_one_or_none()
        if account:
            if new_avatar and account.user.avatar != new_avatar:
                account.user.avatar = new_avatar
                await self.db.commit()
            return await self._create_session(account.user, request)

        user = None
        is_new = False
        if email:
            ures = await self.db.execute(
=======
        account = result.scalar_one_or_none()
        if account:
            return await self._create_session(account.user, request)

        # Email bo'yicha mavjud user tekshiruvi
        user = None
        if email:
            user_result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                select(User)
                .options(selectinload(User.roles))
                .where(User.email == email)
            )
<<<<<<< HEAD
            user = ures.scalar_one_or_none()

        if not user:
            is_new = True
            user = User(
                username=await self._unique_username(),
                email=email or None,
                full_name=data.get("name"),
                avatar=new_avatar,
                google_id=provider_id,
                subscription_tier="FREE",
                xp=0,
                level=1,
                streak=0,
                referral_code=await self._unique_referral_code(),
=======
            user = user_result.scalar_one_or_none()

        # Yangi foydalanuvchi yaratish
        if not user:
            user = User(
                username=await self._generate_unique_username(),
                email=email or None,
                full_name=google_data.get("name"),
                avatar=google_data.get("picture"),
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                is_verified=True,
                status=UserStatus.ACTIVE,
                is_active=True,
            )
            self.db.add(user)
            await self.db.flush()
            await self._attach_default_role(user)
<<<<<<< HEAD
        else:
            user.google_id = provider_id
            if new_avatar and user.avatar != new_avatar:
                user.avatar = new_avatar

        self.db.add(
            SocialAccount(
                user_id=user.id,
                provider=AuthProvider.GOOGLE,
                provider_id=provider_id,
                email=email or None,
                email_verified=data.get("email_verified", False),
            )
        )
        await self.db.commit()

        if is_new:
            await QuotaService.get_or_create(self.db, user.id, user.subscription_tier)

        return await self._create_session(user, request)

    async def link_google(self, user: User, id_token_str: str) -> dict:
        data = self._decode_google_token(id_token_str)
        provider_id = data["sub"]

        dup = await self.db.execute(
            select(SocialAccount.id).where(
                SocialAccount.provider == AuthProvider.GOOGLE,
                SocialAccount.provider_id == provider_id,
            )
        )
        if dup.scalar_one_or_none():
            raise HTTPException(
                400, "This Google account is already linked to another user."
            )

        self.db.add(
            SocialAccount(
                user_id=user.id,
                provider=AuthProvider.GOOGLE,
                provider_id=provider_id,
                email=data.get("email"),
                email_verified=data.get("email_verified", False),
            )
        )
        user.google_id = provider_id
        await self.db.commit()
        return {"success": True, "message": "Google account linked."}

    # =======================================================================
    # Telegram auth
    # =======================================================================

    def _verify_telegram_payload(self, data: dict) -> dict:
        data = dict(data)
        check_hash = data.pop("hash", None)

        if not check_hash:
            raise HTTPException(401, "Telegram hash is missing.")

        auth_date = data.get("auth_date")
        if not auth_date:
            raise HTTPException(401, "Telegram auth_date is missing.")

        try:
            age = int(self._now().timestamp()) - int(auth_date)
        except (ValueError, TypeError):
            raise HTTPException(401, "Telegram auth_date is invalid.")

        if age > self.TELEGRAM_MAX_AGE:
            raise HTTPException(401, "Telegram auth data has expired.")

        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
        secret_key = hashlib.sha256(settings.TELEGRAM_BOT_TOKEN.encode()).digest()

        calculated = hmac.new(
            key=secret_key,
            msg=data_check_string.encode(),
            digestmod=hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(calculated, check_hash):
            raise HTTPException(401, "Telegram signature is invalid.")
=======

        # Google account ni bog'lash
        social_account = SocialAccount(
            user_id=user.id,
            provider=AuthProvider.GOOGLE,
            provider_id=provider_id,
            email=email or None,
            email_verified=google_data.get("email_verified", False),
        )
        self.db.add(social_account)
        await self.db.commit()

        return await self._create_session(user, request)

    # =====================================================
    # 🤖 TELEGRAM AUTH
    # =====================================================

    def _verify_telegram_data(self, data: dict) -> dict:
        data = data.copy()
        check_hash = data.pop("hash", None)

        if not check_hash:
            raise HTTPException(401, "Telegram hash yo'q")

        data_check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
        secret = hashlib.sha256(settings.TELEGRAM_BOT_TOKEN.encode()).digest()
        calculated = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(calculated, check_hash):
            raise HTTPException(401, "Telegram imzosi yaroqsiz")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        return data

    async def telegram_auth(self, payload: dict, request: Request) -> dict:
<<<<<<< HEAD
        data = self._verify_telegram_payload(payload)
        telegram_id = str(data["id"])
        new_avatar = data.get("photo_url")

        res = await self.db.execute(
=======
        telegram_data = self._verify_telegram_data(payload)
        telegram_id = str(telegram_data["id"])

        # Mavjud Telegram account tekshiruvi
        result = await self.db.execute(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            select(SocialAccount)
            .options(selectinload(SocialAccount.user).selectinload(User.roles))
            .where(
                SocialAccount.provider == AuthProvider.TELEGRAM,
                SocialAccount.provider_id == telegram_id,
            )
        )
<<<<<<< HEAD
        account = res.scalar_one_or_none()
        if account:
            if new_avatar and account.user.avatar != new_avatar:
                account.user.avatar = new_avatar
                await self.db.commit()
            return await self._create_session(account.user, request)

        first = data.get("first_name", "")
        last = data.get("last_name", "")

        user = User(
            username=await self._unique_username(data.get("username")),
            full_name=f"{first} {last}".strip() or None,
            telegram_id=telegram_id,
            avatar=new_avatar,
            subscription_tier="FREE",
            xp=0,
            level=1,
            streak=0,
            referral_code=await self._unique_referral_code(),
=======
        account = result.scalar_one_or_none()
        if account:
            return await self._create_session(account.user, request)

        # Yangi foydalanuvchi yaratish
        first = telegram_data.get("first_name", "")
        last = telegram_data.get("last_name", "")
        full_name = f"{first} {last}".strip() or None

        user = User(
            username=await self._generate_unique_username(
                telegram_data.get("username")
            ),
            full_name=full_name,
            telegram_id=telegram_id,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            is_verified=True,
            status=UserStatus.ACTIVE,
            is_active=True,
        )
        self.db.add(user)
        await self.db.flush()
        await self._attach_default_role(user)

<<<<<<< HEAD
        self.db.add(
            SocialAccount(
                user_id=user.id,
                provider=AuthProvider.TELEGRAM,
                provider_id=telegram_id,
            )
        )
        await self.db.commit()

        await QuotaService.get_or_create(self.db, user.id, user.subscription_tier)
        return await self._create_session(user, request)

    async def link_telegram(self, user: User, payload: dict) -> dict:
        data = self._verify_telegram_payload(payload)
        telegram_id = str(data["id"])

        dup = await self.db.execute(
            select(SocialAccount.id).where(
                SocialAccount.provider == AuthProvider.TELEGRAM,
                SocialAccount.provider_id == telegram_id,
            )
        )
        if dup.scalar_one_or_none():
            raise HTTPException(
                400, "This Telegram account is already linked to another user."
            )

        self.db.add(
            SocialAccount(
                user_id=user.id,
                provider=AuthProvider.TELEGRAM,
                provider_id=telegram_id,
            )
        )
        user.telegram_id = telegram_id
        await self.db.commit()
        return {"success": True, "message": "Telegram account linked."}

    # =======================================================================
    # Account setup  (exam-auto-created users)
    # =======================================================================

    async def check_account_setup_token(self, token: str) -> dict:
        res = await self.db.execute(
            select(AccountSetupToken).where(
                AccountSetupToken.token == token,
                AccountSetupToken.is_used == False,
            )
        )
        st = res.scalar_one_or_none()
        if not st or st.is_expired:
            raise HTTPException(400, "Token is invalid or has expired.")

        user_res = await self.db.execute(select(User).where(User.id == st.user_id))
        user = user_res.scalar_one_or_none()
        if not user:
            raise NotFoundException("User not found.")

        return {
            "valid": True,
            "user_id": str(user.id),
            "full_name": user.full_name,
            "email": user.email,
        }

    async def complete_account_setup(
        self, token: str, username: str, password: str, request: Request
    ) -> dict:
        res = await self.db.execute(
            select(AccountSetupToken).where(
                AccountSetupToken.token == token,
                AccountSetupToken.is_used == False,
            )
        )
        st = res.scalar_one_or_none()
        if not st or st.is_expired:
            raise HTTPException(400, "Token is invalid or has expired.")

        user_res = await self.db.execute(
            select(User).options(selectinload(User.roles)).where(User.id == st.user_id)
        )
        user = user_res.scalar_one_or_none()
        if not user:
            raise NotFoundException("User not found.")

        taken = await self.db.execute(
            select(User.id).where(User.username == username.lower(), User.id != user.id)
        )
        if taken.scalar_one_or_none():
            raise HTTPException(400, "That username is already taken.")

        user.username = username.lower()
        user.password_hash = hash_password(password)
        user.is_verified = True
        st.is_used = True
=======
        # Telegram account ni bog'lash
        social_account = SocialAccount(
            user_id=user.id,
            provider=AuthProvider.TELEGRAM,
            provider_id=telegram_id,
        )
        self.db.add(social_account)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self.db.commit()

        return await self._create_session(user, request)
