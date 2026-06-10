<<<<<<< HEAD
# app/modules/users/service.py
import hashlib
import hmac
=======
import hashlib
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
import logging
import os
import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException, UploadFile
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

<<<<<<< HEAD
from app.core.email import send_email
from app.core.security import verify_password
from app.modules.auth.models import PhoneVerification, User
from app.modules.email_templates.templates import get_otp_email_html
from app.modules.users.schemas import UserMeta, UserResponse

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

AVATAR_UPLOAD_DIR = "static/avatars"
MAX_AVATAR_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}

OTP_TTL_MINUTES = 5
OTP_TTL_SECONDS = OTP_TTL_MINUTES * 60
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_COOLDOWN = 60  # seconds

_PRIVATE_IP = re.compile(
    r"https?://(localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0"
    r"|10\.\d+\.\d+\.\d+"
    r"|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+"
    r"|192\.168\.\d+\.\d+"
    r"|169\.254\.\d+\.\d+)(:|/|$)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# OTP helpers  (module-level, stateless)
# ---------------------------------------------------------------------------
=======
from app.modules.auth.models import PhoneVerification, Session, User
from app.core.security import hash_password, verify_password
from app.modules.users.schemas import UserResponse, UserMeta


logger = logging.getLogger(__name__)

UPLOAD_DIR = "static/avatars"
MAX_AVATAR_SIZE = 2 * 1024 * 1024  # 2 MB
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}

OTP_EXPIRE_MINUTES = 5
OTP_MAX_ATTEMPTS = 5


# =====================================================
# 📤 SMS STUB
# =====================================================


async def _send_sms(phone: str, code: str) -> None:
    """SMS yuborish stub. Real da Twilio/Eskiz/Playmobile ishlatiladi."""
    logger.info("[SMS STUB] %s → kod: %s", phone, code)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


def _hash_code(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


<<<<<<< HEAD
def _verify_code(code: str, hashed: str) -> bool:
    """Constant-time OTP comparison."""
    return hmac.compare_digest(_hash_code(code), hashed)


async def _send_otp_email(to: str, code: str) -> None:
    html = get_otp_email_html(code, OTP_TTL_MINUTES)
    await send_email(
        to=to,
        subject="Your phone verification code",
        body=html,
    )
    logger.info("OTP email dispatched to %s", to)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── helpers ──────────────────────────────────────────────────────────────

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

    def _aware(self, dt: datetime) -> datetime:
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    def _deep_merge(self, base: dict, patch: dict) -> dict:
        """Recursively merge *patch* into *base*, skipping None values."""
        result = base.copy()
        for key, val in patch.items():
            if val is None:
                continue
            if (
                key in result
                and isinstance(result[key], dict)
                and isinstance(val, dict)
            ):
                result[key] = self._deep_merge(result[key], val)
            else:
                result[key] = val
        return result

    # ── serialization ────────────────────────────────────────────────────────

    def _serialize(self, user: User) -> UserResponse:
=======
# =====================================================
# 👤 USER SERVICE
# =====================================================


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

    # =====================================================
    # 🧠 DEEP MERGE (meta uchun)
    # =====================================================

    def _deep_merge(self, base: dict, incoming: dict) -> dict:
        result = base.copy()
        for k, v in incoming.items():
            if v is None:
                continue
            if k in result and isinstance(result[k], dict) and isinstance(v, dict):
                result[k] = self._deep_merge(result[k], v)
            else:
                result[k] = v
        return result

    # =====================================================
    # 🔄 SERIALIZE USER
    # =====================================================

    def _serialize_user(self, user: User) -> UserResponse:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        meta = None
        if user.meta:
            try:
                meta = UserMeta.model_validate(user.meta)
<<<<<<< HEAD
            except Exception as exc:
                logger.warning("UserMeta parse error (user=%s): %s", user.id, exc)
=======
            except Exception as e:
                logger.warning("UserMeta parse error (user_id=%s): %s", user.id, e)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        return UserResponse(
            id=user.id,
            public_id=user.public_id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            phone=user.phone,
            phone_verified=user.phone_verified,
            avatar=user.avatar,
            is_verified=user.is_verified,
            is_active=user.is_active,
            status=user.status.value,
            roles=[r.name for r in user.roles] if user.roles else [],
            meta=meta,
            has_password=bool(user.password_hash),
<<<<<<< HEAD
            subscription_tier=user.subscription_tier,
            xp=user.xp,
            level=user.level,
            streak=user.streak,
            referral_code=user.referral_code,
            referred_by_id=user.referred_by_id,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

<<<<<<< HEAD
    async def _ensure_referral_code(self, user: User) -> str:
        if user.referral_code:
            return user.referral_code

        while True:
            candidate = (
                secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8].upper()
            )
            existing = await self.db.execute(
                select(User.id).where(User.referral_code == candidate)
            )
            if not existing.scalar_one_or_none():
                user.referral_code = candidate
                await self.db.commit()
                await self.db.refresh(user)
                return candidate

    # =========================================================================
    # Profile
    # =========================================================================

    async def get_profile(self, user: User) -> UserResponse:
        await self._ensure_referral_code(user)
        return self._serialize(user)

    async def get_referral_summary(self, user: User) -> dict:
        code = await self._ensure_referral_code(user)
        count_res = await self.db.execute(
            select(User.id).where(User.referred_by_id == user.id)
        )
        invited_count = len(count_res.scalars().all())
        return {
            "referral_code": code,
            "invited_count": invited_count,
            "referral_url": f"/register?ref={code}",
        }

    async def update_profile(self, user: User, data) -> dict:
        if data.username is not None:
            dup = await self.db.execute(
                select(User.id).where(
=======
    # =====================================================
    # ✏️ UPDATE PROFILE
    # =====================================================

    async def update_profile(self, user: User, data) -> dict:
        # Username tekshiruvi
        if data.username is not None:
            res = await self.db.execute(
                select(User).where(
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                    User.username == data.username,
                    User.id != user.id,
                )
            )
<<<<<<< HEAD
            if dup.scalar_one_or_none():
                raise HTTPException(400, "That username is already taken.")
            user.username = data.username

        if data.full_name is not None:
            user.full_name = data.full_name

        if data.meta is not None:
            current: dict = user.meta if isinstance(user.meta, dict) else {}
            incoming = data.meta.model_dump(exclude_none=True)
            merged = self._deep_merge(current, incoming)
=======
            if res.scalar_one_or_none():
                raise HTTPException(400, "Bu username band")
            user.username = data.username

        # Full name
        if data.full_name is not None:
            user.full_name = data.full_name

        # Meta — deep merge
        if data.meta is not None:
            current_meta: dict = {}
            if user.meta:
                if isinstance(user.meta, dict):
                    current_meta = user.meta
                else:
                    try:
                        current_meta = user.meta.model_dump()
                    except Exception:
                        current_meta = {}

            incoming = data.meta.model_dump(exclude_none=True)
            merged = self._deep_merge(current_meta, incoming)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            merged.setdefault("version", 1)
            user.meta = merged

        await self.db.commit()
        await self.db.refresh(user)
<<<<<<< HEAD
        return {"user": self._serialize(user), "message": "Profile updated."}

    # =========================================================================
    # Avatar
    # =========================================================================

    async def upload_avatar(self, user: User, file: UploadFile) -> dict:
        if not file.content_type or file.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                400,
                f"Unsupported file type '{file.content_type}'. "
                "Allowed: image/jpeg, image/png, image/webp",
            )

        content = await file.read()
        if not content:
            raise HTTPException(400, "Uploaded file is empty.")
        if len(content) > MAX_AVATAR_BYTES:
            raise HTTPException(400, "File exceeds the 2 MB size limit.")

        ext = (file.filename or "image").rsplit(".", 1)[-1].lower()
=======
        return {"user": self._serialize_user(user), "message": "Profil yangilandi"}

    # =====================================================
    # 🖼 AVATAR — FILE UPLOAD
    # =====================================================

    async def update_avatar(self, user: User, avatar: UploadFile) -> dict:
        if avatar.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                400, f"Fayl turi qabul qilinmaydi. Ruxsat etilganlar: jpeg, png, webp"
            )

        content = await avatar.read()
        if len(content) > MAX_AVATAR_SIZE:
            raise HTTPException(400, "Fayl hajmi 2MB dan oshmasligi kerak")

        ext = (avatar.filename or "image").rsplit(".", 1)[-1].lower()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if ext not in {"jpg", "jpeg", "png", "webp"}:
            ext = "jpg"

        filename = f"{uuid.uuid4()}.{ext}"
<<<<<<< HEAD
        os.makedirs(AVATAR_UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(AVATAR_UPLOAD_DIR, filename)
=======
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, filename)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        with open(file_path, "wb") as f:
            f.write(content)

<<<<<<< HEAD
        # Remove old local avatar file if it was uploaded (not an external URL)
        if user.avatar and user.avatar.startswith("/static/avatars/"):
            old = user.avatar.lstrip("/")
            if os.path.exists(old):
                try:
                    os.remove(old)
                except OSError as exc:
                    logger.warning("Could not remove old avatar '%s': %s", old, exc)
=======
        # Eski avatarni o'chirish
        if user.avatar and user.avatar.startswith("/static/avatars/"):
            old_path = user.avatar.lstrip("/")
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except OSError as e:
                    logger.warning("Eski avatar o'chirilmadi: %s", e)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        user.avatar = f"/static/avatars/{filename}"
        await self.db.commit()
        await self.db.refresh(user)
<<<<<<< HEAD
        return {"avatar": user.avatar, "message": "Avatar updated."}

    async def set_avatar_url(self, user: User, url: str) -> dict:
        if _PRIVATE_IP.match(url):
            raise HTTPException(400, "Private or internal URLs are not allowed.")

        user.avatar = url
        await self.db.commit()
        await self.db.refresh(user)
        return {"avatar": user.avatar, "message": "Avatar updated."}

    # =========================================================================
    # Delete account
    # =========================================================================
=======

        return {
            "success": True,
            "avatar": user.avatar,
            "message": "Avatar yangilandi",
        }

    # =====================================================
    # 🖼 AVATAR — CDN URL
    # =====================================================

    async def confirm_avatar_url(self, user: User, avatar_url: str) -> dict:
        if not re.match(r"^https?://", avatar_url):
            raise HTTPException(400, "Yaroqsiz avatar URL")

        user.avatar = avatar_url
        await self.db.commit()
        await self.db.refresh(user)
        return {"success": True, "avatar": user.avatar, "message": "Avatar yangilandi"}

    # =====================================================
    # 🔐 CHANGE PASSWORD
    # =====================================================

    async def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> dict:
        if not user.password_hash:
            raise HTTPException(400, "Parol yo'q. set_password dan foydalaning.")

        valid, _ = verify_password(current_password, user.password_hash)
        if not valid:
            raise HTTPException(400, "Joriy parol noto'g'ri")

        user.password_hash = hash_password(new_password)
        await self.db.commit()
        return {"success": True, "message": "Parol o'zgartirildi"}

    # =====================================================
    # 🔑 SET PASSWORD
    # =====================================================

    async def set_password(self, user: User, new_password: str) -> dict:
        if user.password_hash:
            raise HTTPException(
                400, "Parol allaqachon mavjud. change_password dan foydalaning."
            )
        user.password_hash = hash_password(new_password)
        await self.db.commit()
        return {"success": True, "message": "Parol o'rnatildi"}

    # =====================================================
    # 🗑 DELETE ACCOUNT
    # =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    async def delete_account(self, user: User, password: Optional[str] = None) -> dict:
        if user.password_hash:
            if not password:
<<<<<<< HEAD
                raise HTTPException(400, "Password is required to delete this account.")
            valid, _ = verify_password(password, user.password_hash)
            if not valid:
                raise HTTPException(400, "Incorrect password.")

        await self.db.delete(user)
        await self.db.commit()
        return {"message": "Account deleted permanently."}

    # =========================================================================
    # Phone update  (two-step OTP flow)
    # =========================================================================

    async def request_phone_update(self, user: User, phone: str) -> dict:
        phone = re.sub(r"\D", "", phone)

        # Phone number must not be already taken by another user
        dup = await self.db.execute(
            select(User.id).where(User.phone == phone, User.id != user.id)
        )
        if dup.scalar_one_or_none():
            raise HTTPException(400, "That phone number is already in use.")

        # Enforce resend cooldown
        last_res = await self.db.execute(
            select(PhoneVerification)
            .where(PhoneVerification.user_id == user.id)
            .order_by(PhoneVerification.created_at.desc())
            .limit(1)
        )
        last = last_res.scalar_one_or_none()
        if last:
            elapsed = (self._now() - self._aware(last.created_at)).total_seconds()
            if elapsed < OTP_RESEND_COOLDOWN:
                wait = int(OTP_RESEND_COOLDOWN - elapsed)
                raise HTTPException(
                    429, f"Please wait {wait} seconds before requesting a new code."
                )

        # Invalidate any outstanding codes for this user
=======
                raise HTTPException(
                    400, "Accountni o'chirish uchun parol talab qilinadi"
                )
            valid, _ = verify_password(password, user.password_hash)
            if not valid:
                raise HTTPException(400, "Parol noto'g'ri")

        await self.db.delete(user)
        await self.db.commit()
        return {"success": True, "message": "Account o'chirildi"}

    # =====================================================
    # 📱 DEVICES / SESSIONS
    # =====================================================

    async def get_devices(self, user: User) -> list:
        res = await self.db.execute(
            select(Session)
            .where(
                Session.user_id == user.id,
                Session.is_revoked == False,
                Session.expires_at > self._now(),
            )
            .order_by(Session.created_at.desc())
        )
        return res.scalars().all()

    async def revoke_device(self, user: User, session_id: str) -> dict:
        res = await self.db.execute(
            select(Session).where(
                Session.id == uuid.UUID(session_id),   # ✅
                Session.user_id == user.id,
            )
        )
        session = res.scalar_one_or_none()

        if not session:
            raise HTTPException(404, "Sessiya topilmadi")

        session.is_revoked = True
        await self.db.commit()
        return {"success": True, "message": "Qurilma chiqarildi"}

    async def revoke_other_devices(self, user: User, current_session_id: str) -> dict:
        await self.db.execute(
            update(Session)
            .where(
                Session.user_id == user.id,
                Session.id != current_session_id,
            )
            .values(is_revoked=True)
        )
        await self.db.commit()
        return {"success": True, "message": "Boshqa qurilmalar chiqarildi"}

    # =====================================================
    # 📞 PHONE UPDATE — 1-bosqich: OTP yuborish
    # =====================================================

    async def request_phone_update(self, user: User, phone: str) -> dict:
        # Boshqa foydalanuvchi shu raqamda?
        res = await self.db.execute(
            select(User).where(
                User.phone == phone,
                User.id != user.id,
            )
        )
        if res.scalar_one_or_none():
            raise HTTPException(400, "Bu telefon raqam allaqachon band")

        # Oldingi kodlarni bekor qilish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self.db.execute(
            update(PhoneVerification)
            .where(
                PhoneVerification.user_id == user.id,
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
                code_hash=_hash_code(code),
                expires_at=self._now() + timedelta(seconds=OTP_TTL_SECONDS),
            )
        )
        await self.db.commit()

        if not user.email:
            raise HTTPException(
                400,
                "An email address is required because phone verification currently uses email.",
            )

        await _send_otp_email(user.email, code)
        destination = f"email {user.email}"

        return {
            "message": f"Verification code sent to {destination}.",
            "expires_in": OTP_TTL_SECONDS,
        }

    async def verify_phone_update(self, user: User, phone: str, code: str) -> dict:
        phone = re.sub(r"\D", "", phone)

=======
        # OTP yaratish
        code = str(secrets.randbelow(900000) + 100000)
        expires_at = self._now() + timedelta(minutes=OTP_EXPIRE_MINUTES)

        verification = PhoneVerification(
            user_id=user.id,
            phone=phone,
            code_hash=_hash_code(code),
            expires_at=expires_at,
        )
        self.db.add(verification)
        await self.db.commit()

        await _send_sms(phone, code)

        return {
            "success": True,
            "message": f"SMS yuborildi. Kod {OTP_EXPIRE_MINUTES} daqiqa amal qiladi.",
            "expires_in": OTP_EXPIRE_MINUTES * 60,
        }

    # =====================================================
    # 📞 PHONE UPDATE — 2-bosqich: OTP tasdiqlash
    # =====================================================

    async def verify_phone_update(self, user: User, phone: str, code: str) -> dict:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        res = await self.db.execute(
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
                400, "No pending verification found. Please request a new code."
            )

        if self._aware(v.expires_at) < self._now():
            v.is_used = True
            await self.db.commit()
            raise HTTPException(410, "Code has expired. Please request a new one.")

        if v.attempts >= OTP_MAX_ATTEMPTS:
            v.is_used = True
            await self.db.commit()
            raise HTTPException(
                429, "Too many failed attempts. Please request a new code."
            )

        if not _verify_code(code, v.code_hash):
            v.attempts += 1
            remaining = OTP_MAX_ATTEMPTS - v.attempts
            await self.db.commit()
            raise HTTPException(
                400, f"Incorrect code. {remaining} attempt(s) remaining."
            )

        v.is_used = True
        user.phone = phone
        user.phone_verified = True
        await self.db.commit()
        await self.db.refresh(user)

        return {"phone": user.phone, "message": "Phone number verified and updated."}
=======
        verification = res.scalar_one_or_none()

        if not verification:
            raise HTTPException(400, "Faol verifikatsiya topilmadi. Qaytadan so'rang.")

        if self._now() > verification.expires_at:
            verification.is_used = True
            await self.db.commit()
            raise HTTPException(400, "Kod muddati o'tgan. Qaytadan so'rang.")

        if verification.attempts >= OTP_MAX_ATTEMPTS:
            verification.is_used = True
            await self.db.commit()
            raise HTTPException(
                429,
                f"Ko'p noto'g'ri urinish ({OTP_MAX_ATTEMPTS} ta). Qaytadan so'rang.",
            )

        verification.attempts += 1

        if verification.code_hash != _hash_code(code):
            await self.db.commit()
            remaining = OTP_MAX_ATTEMPTS - verification.attempts
            raise HTTPException(400, f"Noto'g'ri kod. Qolgan urinish: {remaining}")

        verification.is_used = True
        user.phone = phone
        user.phone_verified = True

        await self.db.commit()
        await self.db.refresh(user)

        return {
            "success": True,
            "message": "Telefon raqam tasdiqlandi",
            "phone": user.phone,
        }
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
