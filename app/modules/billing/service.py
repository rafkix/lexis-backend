# app/modules/billing/service.py
import uuid
import math
<<<<<<< HEAD
import base64
import binascii
import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, func, or_, update
=======
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, func, or_
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.billing.models import (
    Plan,
    Subscription,
    Payment,
    SubscriptionRequest,
    PromoCode,
    PromoCodeUsage,
    SubscriptionStatus,
    SubscriptionRequestStatus,
    PaymentStatus,
    PaymentProvider,
    DiscountType,
    PlanInterval,
)
from app.modules.billing.schemas import (
    PlanCreate,
    PlanUpdate,
    SubscribeRequest,
    CancelRequest,
    ManualPaymentCreate,
    SubscriptionRequestCreate,
    SubscriptionRequestReview,
    PromoCodeCreate,
    PromoCodeUpdate,
<<<<<<< HEAD
    SubscriptionUpdate,
)
from app.modules.auth.models import User
from app.modules.notifications.service import NotificationService
from app.modules.notifications.models import NotificationType
from app.modules.quota.service import QuotaService as _QuotaService
from app.modules.billing.email_templates import send_subscription_email

logger = logging.getLogger(__name__)

# ─── Plan slug → subscription tier xaritasi ──────────────────────────────────
=======
)
from app.modules.auth.models import User


# ─── Plan slug → subscription tier xaritasi ──────────────────────────────────
# Plan slug lari: "free", "premium", "pro" va boshqalar
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
_PLAN_SLUG_TO_TIER: dict[str, str] = {
    "free": "FREE",
    "premium": "PREMIUM",
    "pro": "PRO",
<<<<<<< HEAD
}

ALLOWED_MIME_TYPES = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
    "application/pdf": "pdf",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
PAYMENT_PROOF_DIR = os.environ.get(
    "PAYMENT_PROOF_DIR", os.path.join("private", "payment-proofs")
)


def _resolve_tier(plan: Plan) -> str:
=======
    # Boshqa sluglar qo'shilsa shu yerga yoziladi
}


def _resolve_tier(plan: Plan) -> str:
    """Plan slug asosida subscription_tier qiymatini qaytaradi."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return _PLAN_SLUG_TO_TIER.get(plan.slug.lower(), "PREMIUM")


class BillingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _now(self) -> datetime:
<<<<<<< HEAD
        return datetime.now(timezone.utc)

    @staticmethod
    def _as_utc(dt: datetime) -> datetime:
        """DB dan kelgan naive datetime ni UTC-aware ga o'tkazadi."""
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt
=======
        return datetime.utcnow()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    # ════════════════════════════════════════════════════════════════
    # PLANS
    # ════════════════════════════════════════════════════════════════

    async def get_plans(self, only_active: bool = True) -> list[Plan]:
        stmt = select(Plan).order_by(Plan.sort_order, Plan.price)
        if only_active:
            stmt = stmt.where(Plan.is_active == True)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_plan_by_slug(self, slug: str) -> Optional[Plan]:
        result = await self.db.execute(select(Plan).where(Plan.slug == slug))
        return result.scalar_one_or_none()

    async def get_plan_by_id(self, plan_id: uuid.UUID) -> Optional[Plan]:
        result = await self.db.execute(select(Plan).where(Plan.id == plan_id))
        return result.scalar_one_or_none()

    async def create_plan(self, data: PlanCreate) -> Plan:
        existing = await self.get_plan_by_slug(data.slug)
        if existing:
            raise ValueError(f"Slug '{data.slug}' already exists")
        plan = Plan(**data.model_dump())
        self.db.add(plan)
        await self.db.commit()
        await self.db.refresh(plan)
        return plan

    async def update_plan(self, plan_id: uuid.UUID, data: PlanUpdate) -> Plan:
        plan = await self.get_plan_by_id(plan_id)
        if not plan:
            raise ValueError("Plan not found")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(plan, field, value)
        plan.updated_at = self._now()
        await self.db.commit()
        await self.db.refresh(plan)
        return plan

    async def delete_plan(self, plan_id: uuid.UUID) -> None:
        plan = await self.get_plan_by_id(plan_id)
        if not plan:
            raise ValueError("Plan not found")
        plan.is_active = False
        plan.updated_at = self._now()
        await self.db.commit()

    # ════════════════════════════════════════════════════════════════
    # PROMO CODES
    # ════════════════════════════════════════════════════════════════

    async def get_promo_code_by_code(self, code: str) -> Optional[PromoCode]:
        result = await self.db.execute(
            select(PromoCode).where(PromoCode.code == code.upper())
        )
        return result.scalar_one_or_none()

    async def get_promo_code_by_id(self, promo_id: uuid.UUID) -> Optional[PromoCode]:
        result = await self.db.execute(
            select(PromoCode).where(PromoCode.id == promo_id)
        )
        return result.scalar_one_or_none()

    async def create_promo_code(self, data: PromoCodeCreate) -> PromoCode:
<<<<<<< HEAD
        if data.discount_type == DiscountType.PERCENT and not (
            0 < data.discount_value <= 100
        ):
            raise ValueError("Foiz discountsi 1 dan 100 gacha bo'lishi kerak")

        existing = await self.get_promo_code_by_code(data.code)
        if existing:
            raise ValueError(f"Promo code '{data.code}' already exists")
=======
        # Foiz chegirmasi 1–100 orasida bo'lishi kerak
        if data.discount_type == DiscountType.PERCENT and not (
            0 < data.discount_value <= 100
        ):
            raise ValueError("Foiz chegirmasi 1 dan 100 gacha bo'lishi kerak")

        existing = await self.get_promo_code_by_code(data.code)
        if existing:
            raise ValueError(f"'{data.code}' kodi allaqachon mavjud")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        payload = data.model_dump()
        payload["code"] = data.code.upper()
        if payload.get("valid_from") is None:
            payload["valid_from"] = self._now()

        promo = PromoCode(**payload)
        self.db.add(promo)
        await self.db.commit()
        await self.db.refresh(promo)
<<<<<<< HEAD
        # Notify all users about the new promo code
        notification_service = NotificationService(self.db)
        await notification_service.broadcast(
            {
                "title": "New Promo Code Available",
                "message": f"Promo code {promo.code} offers a "
                f"{promo.discount_value}{'%' if promo.discount_type == DiscountType.PERCENT else ''} discount. "
                f"{'Valid until ' + promo.valid_until.strftime('%Y-%m-%d') if promo.valid_until else 'No expiration.'}",
            }
        )
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return promo

    async def update_promo_code(
        self, promo_id: uuid.UUID, data: PromoCodeUpdate
    ) -> PromoCode:
        promo = await self.get_promo_code_by_id(promo_id)
        if not promo:
            raise ValueError("Promo kod topilmadi")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(promo, field, value)
        promo.updated_at = self._now()
        await self.db.commit()
        await self.db.refresh(promo)
        return promo

    async def delete_promo_code(self, promo_id: uuid.UUID) -> None:
        promo = await self.get_promo_code_by_id(promo_id)
        if not promo:
            raise ValueError("Promo kod topilmadi")
        promo.is_active = False
        promo.updated_at = self._now()
        await self.db.commit()

    async def list_promo_codes(
        self,
        page: int = 1,
        size: int = 20,
        only_active: bool = False,
    ) -> dict:
        stmt = select(PromoCode).order_by(PromoCode.created_at.desc())
        if only_active:
            stmt = stmt.where(PromoCode.is_active == True)
        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()
        items = (
            (await self.db.execute(stmt.offset((page - 1) * size).limit(size)))
            .scalars()
            .all()
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size,
            "pages": math.ceil(total / size) if total else 0,
        }

    def _calc_discount(self, promo: PromoCode, original_price: float) -> float:
<<<<<<< HEAD
        if promo.discount_type == DiscountType.PERCENT:
            return round(original_price * promo.discount_value / 100, 2)
=======
        """Chegirma miqdorini hisoblaydi."""
        if promo.discount_type == DiscountType.PERCENT:
            return round(original_price * promo.discount_value / 100, 2)
        # FIXED
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return min(promo.discount_value, original_price)

    async def _validate_promo(
        self,
        code: str,
        plan: Plan,
        user_id: uuid.UUID,
    ) -> PromoCode:
<<<<<<< HEAD
=======
        """
        Promo kodni tekshiradi. Xato bo'lsa ValueError ko'taradi.
        To'g'ri bo'lsa PromoCode qaytaradi.
        """
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        promo = await self.get_promo_code_by_code(code)
        if not promo:
            raise ValueError("Promo kod topilmadi")
        if not promo.is_active:
            raise ValueError("Promo kod faol emas")

        now = self._now()
<<<<<<< HEAD
        if self._as_utc(promo.valid_from) > now:
            raise ValueError("Promo kod hali kuchga kirmagan")
        if promo.valid_until and self._as_utc(promo.valid_until) < now:
=======
        if promo.valid_from > now:
            raise ValueError("Promo kod hali kuchga kirmagan")
        if promo.valid_until and promo.valid_until < now:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            raise ValueError("Promo kod muddati tugagan")
        if promo.max_uses is not None and promo.uses_count >= promo.max_uses:
            raise ValueError("Promo kod ishlatish limiti tugagan")

<<<<<<< HEAD
        if promo.plan_id and promo.plan_id != plan.id:
            raise ValueError("This promo code is not valid for the selected plan")

=======
        # Plan cheklovi
        if promo.plan_id and promo.plan_id != plan.id:
            raise ValueError("Bu promo kod ushbu plan uchun mos emas")

        # Bir foydalanuvchi bir marta
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if promo.one_per_user:
            used = await self.db.execute(
                select(PromoCodeUsage).where(
                    PromoCodeUsage.promo_code_id == promo.id,
                    PromoCodeUsage.user_id == user_id,
                )
            )
            if used.scalar_one_or_none():
                raise ValueError("Siz bu promo kodni allaqachon ishlatgansiz")

        return promo

    async def validate_promo_code(
        self, code: str, plan_slug: str, user_id: uuid.UUID
    ) -> dict:
        """
<<<<<<< HEAD
        FIX #2/#3: discount_percent field qo'shildi (frontend kutadi).
        validate_promo_code endi har doim dict qaytaradi (valid yoki invalid),
        router try/except bilan 400 qaytaradi faqat plan_slug noto'g'ri bo'lsa.
        Promo kod noto'g'ri bo'lsa — valid:False + message bilan 200 qaytaradi
        (frontend uchun user-friendly).
=======
        Foydalanuvchiga promo kod natijasini qaytaradi (hali ishlatmaydi).
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        """
        plan = await self.get_plan_by_slug(plan_slug)
        if not plan:
            raise ValueError("Plan topilmadi")

        try:
            promo = await self._validate_promo(code, plan, user_id)
            discount_amount = self._calc_discount(promo, plan.price)
            final_price = max(0.0, plan.price - discount_amount)
<<<<<<< HEAD
            discount_percent = (
                promo.discount_value
                if promo.discount_type == DiscountType.PERCENT
                else None
            )
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            return {
                "valid": True,
                "code": promo.code,
                "discount_type": promo.discount_type,
                "discount_value": promo.discount_value,
<<<<<<< HEAD
                "discount_percent": discount_percent,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                "original_price": plan.price,
                "discount_amount": discount_amount,
                "final_price": final_price,
                "message": None,
            }
        except ValueError as e:
            return {
                "valid": False,
                "code": code.upper(),
                "discount_type": DiscountType.PERCENT,
                "discount_value": 0,
<<<<<<< HEAD
                "discount_percent": None,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                "original_price": plan.price,
                "discount_amount": 0,
                "final_price": plan.price,
                "message": str(e),
            }

<<<<<<< HEAD
    # FIX #1: _apply_promo endi _validate_promo ni qayta chaqirmaydi.
    # Barcha chaqiruvchilar _validate_promo ni oldin chaqirib, promo obyektini
    # argument sifatida uzatadi. Bu ikki marta DB so'rovini va TOCTOU xavfini yo'q qiladi.
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def _apply_promo(
        self,
        promo: PromoCode,
        user_id: uuid.UUID,
<<<<<<< HEAD
        discount_amount: float,
        payment_id: Optional[uuid.UUID] = None,
        request_id: Optional[uuid.UUID] = None,
    ) -> None:
        """
        Promo kodni atomik ravishda qo'llaydi: uses_count oshiradi va PromoCodeUsage yozadi.
        Chaqiruvchi _validate_promo ni oldin chaqirib, discount_amount ni hisoblagan bo'lishi shart.
        """
        result = await self.db.execute(
            update(PromoCode)
            .where(
                PromoCode.id == promo.id,
                or_(
                    PromoCode.max_uses.is_(None),
                    PromoCode.uses_count < PromoCode.max_uses,
                ),
            )
            .values(uses_count=PromoCode.uses_count + 1, updated_at=self._now())
        )
        if result.rowcount != 1:
            raise ValueError("Promo kod ishlatish limiti tugagan (race condition)")
=======
        plan: Plan,
        payment_id: Optional[uuid.UUID] = None,
        request_id: Optional[uuid.UUID] = None,
    ) -> float:
        """
        Promo kodni rasman ishlatadi:
        - uses_count oshiradi
        - PromoCodeUsage yozadi
        Chegirma miqdorini qaytaradi.
        """
        discount_amount = self._calc_discount(promo, plan.price)
        promo.uses_count += 1
        promo.updated_at = self._now()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        usage = PromoCodeUsage(
            promo_code_id=promo.id,
            user_id=user_id,
            payment_id=payment_id,
            subscription_request_id=request_id,
            discount_amount=discount_amount,
        )
        self.db.add(usage)
<<<<<<< HEAD
        # FIX #6: flush to detect constraint violations before commit
        await self.db.flush()

    # ════════════════════════════════════════════════════════════════
    # SCREENSHOT UPLOAD  (base64 → storage)
    # ════════════════════════════════════════════════════════════════
    async def _upload_payment_proof(
        self,
        base64_data: str,
        user_id: uuid.UUID,
    ) -> str:
        """
        Save payment proof locally and return a private storage path.
        """

        # no file mode
        if not base64_data or base64_data.strip() == "":
            return "manual-confirmation"

        mime_type = None

        # Parse data URI: data:image/png;base64,...
        if base64_data.startswith("data:"):
            try:
                header, encoded = base64_data.split(",", 1)
                mime_type = header.split(";")[0].replace("data:", "").strip()
                base64_data = encoded
            except Exception:
                raise ValueError("Invalid file format")

        try:
            file_bytes = base64.b64decode(
                base64_data,
                validate=True,
            )
        except (binascii.Error, ValueError):
            raise ValueError("Invalid base64 file")

        # size validation
        if len(file_bytes) > MAX_FILE_SIZE:
            raise ValueError("File exceeds 10MB limit")

        # detect mime type from magic bytes if not provided via data URI
        if not mime_type:
            if file_bytes.startswith(b"%PDF"):
                mime_type = "application/pdf"
            elif file_bytes.startswith(b"\x89PNG"):
                mime_type = "image/png"
            elif file_bytes.startswith(b"\xff\xd8"):
                mime_type = "image/jpeg"
            elif file_bytes.startswith(b"RIFF"):
                mime_type = "image/webp"

        if mime_type not in ALLOWED_MIME_TYPES:
            raise ValueError("Only PNG, JPG, WEBP and PDF files are allowed")

        extension = ALLOWED_MIME_TYPES[mime_type]

        # create directory and save file outside public static storage
        directory = os.path.join(PAYMENT_PROOF_DIR, str(user_id))
        os.makedirs(directory, exist_ok=True)

        filename = f"{uuid.uuid4()}.{extension}"
        filepath = os.path.join(directory, filename)

        with open(filepath, "wb") as f:
            f.write(file_bytes)

        logger.info("Payment proof uploaded: %s", filepath)

        return os.path.join(directory, filename)

    # ════════════════════════════════════════════════════════════════
    # USER TIER  (markazlashtirilgan yordamchi)
    # ════════════════════════════════════════════════════════════════

    async def _activate_user_tier(
        self,
        user_id: uuid.UUID,
        plan: Plan,
        end_date: Optional[datetime],
    ) -> None:
        user_res = await self.db.execute(select(User).where(User.id == user_id))
        user_obj = user_res.scalar_one_or_none()
        if not user_obj:
            return

        new_tier = _resolve_tier(plan)
        user_obj.subscription_tier = new_tier
        user_obj.subscription_tier_expires_at = end_date

        try:
            await _QuotaService.admin_reset_user(self.db, user_id, new_tier)
        except Exception as e:
            logger.warning(
                "Quota reset failed for user %s after tier activation: %s", user_id, e
            )

    async def _deactivate_user_tier(self, user_id: uuid.UUID) -> None:
        """Subscription bekor bo'lganda FREE ga qaytaradi."""
        user_res = await self.db.execute(select(User).where(User.id == user_id))
        user_obj = user_res.scalar_one_or_none()
        if not user_obj:
            return
        user_obj.subscription_tier = "FREE"
        user_obj.subscription_tier_expires_at = None

        try:
            await _QuotaService.admin_reset_user(self.db, user_id, "FREE")
        except Exception as e:
            logger.warning("Quota reset to FREE failed for user %s: %s", user_id, e)
=======
        return discount_amount
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    # ════════════════════════════════════════════════════════════════
    # SUBSCRIPTIONS
    # ════════════════════════════════════════════════════════════════

    async def get_active_subscription(
        self, user_id: uuid.UUID
    ) -> Optional[Subscription]:
        now = self._now()
        result = await self.db.execute(
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(
                Subscription.user_id == user_id,
                Subscription.status.in_(
                    [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL]
                ),
<<<<<<< HEAD
=======
                # Muddati o'tmagan yoki lifetime (end_date=NULL)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
                or_(Subscription.end_date.is_(None), Subscription.end_date > now),
            )
            .order_by(Subscription.created_at.desc())
        )
        return result.scalars().first()

    async def get_user_subscriptions(self, user_id: uuid.UUID) -> list[Subscription]:
        result = await self.db.execute(
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(Subscription.user_id == user_id)
            .order_by(Subscription.created_at.desc())
        )
        return result.scalars().all()

    def _calc_end_date(self, plan: Plan, now: datetime) -> Optional[datetime]:
<<<<<<< HEAD
        if plan.interval == PlanInterval.DAILY:
            return now + timedelta(days=1 * plan.interval_count)
        elif plan.interval == PlanInterval.MONTHLY:
=======
        if plan.interval == PlanInterval.MONTHLY:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            return now + timedelta(days=30 * plan.interval_count)
        elif plan.interval == PlanInterval.YEARLY:
            return now + timedelta(days=365 * plan.interval_count)
        return None  # lifetime

    async def subscribe(
        self,
        user: User,
        data: SubscribeRequest,
    ) -> tuple[Subscription, Payment]:
        plan = await self.get_plan_by_slug(data.plan_slug)
        if not plan:
            raise ValueError("Plan topilmadi")
        if not plan.is_active:
<<<<<<< HEAD
            raise ValueError("Bu plan hozirda mavjud emas")

        # FIX #2: _validate_promo bir marta chaqiriladi, natija _apply_promo ga uzatiladi.
=======
            raise ValueError("Bu plan mavjud emas")

        # Promo kodni tekshirish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        promo: Optional[PromoCode] = None
        discount_amount = 0.0
        if data.promo_code:
            promo = await self._validate_promo(data.promo_code, plan, user.id)
            discount_amount = self._calc_discount(promo, plan.price)

        final_price = max(0.0, plan.price - discount_amount)

<<<<<<< HEAD
=======
        # Mavjud aktiv obunani bekor qilish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        active = await self.get_active_subscription(user.id)
        if active:
            active.status = SubscriptionStatus.CANCELLED
            active.cancelled_at = self._now()
<<<<<<< HEAD
            active.cancel_reason = "Upgraded to new plan"
=======
            active.cancel_reason = "Yangi planga o'tildi"
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            active.updated_at = self._now()

        now = self._now()
        end_date = self._calc_end_date(plan, now)

        trial_end = None
<<<<<<< HEAD
        sub_status = (
            SubscriptionStatus.ACTIVE
            if final_price == 0.0
            else SubscriptionStatus.PAUSED
        )
=======
        sub_status = SubscriptionStatus.ACTIVE
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if plan.trial_days > 0:
            trial_end = now + timedelta(days=plan.trial_days)
            sub_status = SubscriptionStatus.TRIAL

        subscription = Subscription(
            user_id=user.id,
            plan_id=plan.id,
            status=sub_status,
            start_date=now,
            end_date=end_date,
            trial_end_date=trial_end,
            auto_renew=data.auto_renew,
        )
        self.db.add(subscription)
        await self.db.flush()

        payment = Payment(
            user_id=user.id,
            subscription_id=subscription.id,
            plan_id=plan.id,
            amount=final_price,
            original_amount=plan.price,
            currency=plan.currency,
<<<<<<< HEAD
            status=PaymentStatus.COMPLETED
            if final_price == 0.0
            else PaymentStatus.PENDING,
            provider=data.provider,
            description=f"{plan.name} - subscription",
            promo_code_id=promo.id if promo else None,
            discount_amount=discount_amount,
            paid_at=now if final_price == 0.0 else None,
=======
            status=PaymentStatus.PENDING,
            provider=data.provider,
            description=f"{plan.name} - obuna",
            promo_code_id=promo.id if promo else None,
            discount_amount=discount_amount,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        )
        self.db.add(payment)
        await self.db.flush()

<<<<<<< HEAD
        # FIX #2: _apply_promo endi discount_amount ni argument sifatida oladi,
        # ichida _validate_promo qayta chaqirilmaydi.
        if promo and payment.status == PaymentStatus.COMPLETED:
            await self._apply_promo(
                promo, user.id, discount_amount, payment_id=payment.id
            )

        if final_price == 0.0:
            await self._activate_user_tier(user.id, plan, end_date)

        await self.db.commit()

        # FIX #3: notification faqat to'lov holati COMPLETED bo'lganda yoki
        # PAUSED bo'lsa boshqa matn bilan yuboriladi.
        try:
            notification_service = NotificationService(self.db)
            if payment.status == PaymentStatus.COMPLETED:
                notif_message = f"Siz {plan.name} subscriptionsini sotib oldingiz."
            else:
                notif_message = (
                    f"{plan.name} uchun arizangiz qabul qilindi. "
                    "To'lov tasdiqlanganidan so'ng faollashadi."
                )
            await notification_service.send(
                user_id=user.id,
                title="Subscription",
                message=notif_message,
                type=NotificationType.SUBSCRIPTION,
                data={"subscription_id": str(subscription.id), "plan_id": str(plan.id)},
            )
            if user.email:
                await send_subscription_email(
                    user.email, user.full_name, plan, subscription
                )
        except Exception as e:
            logger.warning("Subscription notification failed: %s", e)

=======
        # Promo kodni rasman qo'llash
        if promo:
            await self._apply_promo(promo, user.id, plan, payment_id=payment.id)

        await self.db.commit()

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        result = await self.db.execute(
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(Subscription.id == subscription.id)
        )
        subscription = result.scalar_one()
<<<<<<< HEAD
=======

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self.db.refresh(payment)
        return subscription, payment

    async def cancel_subscription(
        self,
        user_id: uuid.UUID,
        data: CancelRequest,
    ) -> Subscription:
<<<<<<< HEAD
        # FIX #5: plan ni selectinload qilish (async session da lazy load xatosi bo'lmasligi uchun)
        result = await self.db.execute(
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(
                Subscription.user_id == user_id,
                Subscription.status.in_(
                    [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL]
                ),
                or_(
                    Subscription.end_date.is_(None),
                    Subscription.end_date > self._now(),
                ),
            )
            .order_by(Subscription.created_at.desc())
        )
        sub = result.scalars().first()
        if not sub:
            raise ValueError("Faol subscription topilmadi")

=======
        sub = await self.get_active_subscription(user_id)
        if not sub:
            raise ValueError("Faol obuna topilmadi")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        sub.status = SubscriptionStatus.CANCELLED
        sub.cancelled_at = self._now()
        sub.cancel_reason = data.reason
        sub.auto_renew = False
        sub.updated_at = self._now()

<<<<<<< HEAD
        await self._deactivate_user_tier(user_id)

        await self.db.commit()

        try:
            notification_service = NotificationService(self.db)
            plan_name = sub.plan.name if sub.plan else "Subscription"
            await notification_service.send(
                user_id=user_id,
                title="Subscription cancelled",
                message=f"Your {plan_name} subscription has been canceled.",
                type=NotificationType.SUBSCRIPTION,
                data={"subscription_id": str(sub.id), "status": "cancelled"},
            )
        except Exception as e:
            logger.warning("Cancel notification failed: %s", e)

        await self.db.refresh(sub)
        return sub

=======
        # Foydalanuvchi tierini FREE ga qaytarish
        user_result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user_obj = user_result.scalar_one_or_none()
        if user_obj:
            user_obj.subscription_tier = "FREE"
            user_obj.subscription_tier_expires_at = None

        await self.db.commit()
        await self.db.refresh(sub)
        await self.db.refresh(sub, attribute_names=["plan"])
        return sub
    
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    # ════════════════════════════════════════════════════════════════
    # SUBSCRIPTION REQUESTS  (screenshot / manual payment flow)
    # ════════════════════════════════════════════════════════════════

    async def create_subscription_request(
        self,
        user: User,
        data: SubscriptionRequestCreate,
    ) -> SubscriptionRequest:
<<<<<<< HEAD

        plan = await self.get_plan_by_slug(data.plan_slug)

        if not plan:
            raise ValueError("Plan topilmadi")

        if not plan.is_active:
            raise ValueError("Bu plan hozirda mavjud emas")

=======
        plan = await self.get_plan_by_slug(data.plan_slug)
        if not plan:
            raise ValueError("Plan topilmadi")
        if not plan.is_active:
            raise ValueError("Bu plan mavjud emas")

        # Kutilayotgan takroriy so'rov oldini olish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        existing = await self.db.execute(
            select(SubscriptionRequest).where(
                SubscriptionRequest.user_id == user.id,
                SubscriptionRequest.status == SubscriptionRequestStatus.PENDING,
            )
        )
<<<<<<< HEAD

        if existing.scalar_one_or_none():
            raise ValueError("You already have a pending subscription request")

        promo: Optional[PromoCode] = None
        discount_amount = 0.0

=======
        if existing.scalar_one_or_none():
            raise ValueError("Sizning kutilayotgan so'rovingiz allaqachon mavjud")

        # Promo kodni tekshirish
        promo: Optional[PromoCode] = None
        discount_amount = 0.0
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if data.promo_code:
            promo = await self._validate_promo(data.promo_code, plan, user.id)
            discount_amount = self._calc_discount(promo, plan.price)

<<<<<<< HEAD
        if data.screenshot and data.screenshot.strip():
            screenshot_url = await self._upload_payment_proof(data.screenshot, user.id)
        else:
            screenshot_url = "manual-confirmation"

        req = SubscriptionRequest(
            user_id=user.id,
            plan_id=plan.id,
            screenshot_url=screenshot_url,
=======
        req = SubscriptionRequest(
            user_id=user.id,
            plan_id=plan.id,
            screenshot_url=data.screenshot_url,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            note=data.note,
            promo_code_id=promo.id if promo else None,
            discount_amount=discount_amount,
            original_amount=plan.price,
        )
<<<<<<< HEAD

        self.db.add(req)
        # FIX #5: bitta flush yetarli, commit oldidan ikkinchi flush shart emas.
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(req)
        await self.db.refresh(req, attribute_names=["plan"])

        # So'rov yuborilganda foydalanuvchiga notification
        try:
            notification_service = NotificationService(self.db)
            await notification_service.send(
                user_id=user.id,
                title="So'rovingiz qabul qilindi",
                message=f"\"{plan.name}\" uchun to'lov so'rovingiz qabul qilindi. Admin ko'rib chiqadi.",
                type=NotificationType.SUBSCRIPTION,
                data={"request_id": str(req.id), "status": "pending"},
            )
        except Exception as e:
            logger.warning("Request created notification failed: %s", e)

=======
        self.db.add(req)
        await self.db.flush()

        # Promo kodni rasman qo'llash
        if promo:
            await self._apply_promo(promo, user.id, plan, request_id=req.id)

        await self.db.commit()
        await self.db.refresh(req)
        await self.db.refresh(req, attribute_names=["plan"])
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return req

    async def get_my_requests(
        self, user_id: uuid.UUID, page: int = 1, size: int = 20
    ) -> dict:
        stmt = (
            select(SubscriptionRequest)
            .options(selectinload(SubscriptionRequest.plan))
            .where(SubscriptionRequest.user_id == user_id)
            .order_by(SubscriptionRequest.created_at.desc())
        )
        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()
        items = (
            (await self.db.execute(stmt.offset((page - 1) * size).limit(size)))
            .scalars()
            .all()
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size,
            "pages": math.ceil(total / size) if total else 0,
        }

    async def get_all_requests(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[SubscriptionRequestStatus] = None,
    ) -> dict:
        stmt = (
            select(SubscriptionRequest)
            .options(
                selectinload(SubscriptionRequest.plan),
                selectinload(SubscriptionRequest.user),
            )
            .order_by(SubscriptionRequest.created_at.desc())
        )
        if status:
            stmt = stmt.where(SubscriptionRequest.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()
        items = (
            (await self.db.execute(stmt.offset((page - 1) * size).limit(size)))
            .scalars()
            .all()
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size,
            "pages": math.ceil(total / size) if total else 0,
        }

    async def review_subscription_request(
        self,
        request_id: uuid.UUID,
        admin: User,
        data: SubscriptionRequestReview,
    ) -> SubscriptionRequest:
<<<<<<< HEAD
=======
        """Admin so'rovni tasdiqlaydi yoki rad etadi."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        result = await self.db.execute(
            select(SubscriptionRequest)
            .options(selectinload(SubscriptionRequest.plan))
            .where(SubscriptionRequest.id == request_id)
        )
        req = result.scalar_one_or_none()
        if not req:
            raise ValueError("So'rov topilmadi")
        if req.status != SubscriptionRequestStatus.PENDING:
            raise ValueError("So'rov allaqachon ko'rib chiqilgan")

        now = self._now()
        req.reviewed_by = admin.id
        req.reviewed_at = now
        req.updated_at = now

<<<<<<< HEAD
        # So'rovni yuborgan foydalanuvchini olish (email va notification uchun)
        user_res = await self.db.execute(select(User).where(User.id == req.user_id))
        user = user_res.scalar_one_or_none()

=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        if data.action == "approve":
            req.status = SubscriptionRequestStatus.APPROVED

            plan = req.plan
            active = await self.get_active_subscription(req.user_id)
            if active:
                active.status = SubscriptionStatus.CANCELLED
                active.cancelled_at = now
                active.cancel_reason = "Admin tasdiqlagan so'rov bilan almashtirildi"
                active.updated_at = now

            end_date = self._calc_end_date(plan, now)

            subscription = Subscription(
                user_id=req.user_id,
                plan_id=plan.id,
                status=SubscriptionStatus.ACTIVE,
                start_date=now,
                end_date=end_date,
                auto_renew=False,
            )
            self.db.add(subscription)
            await self.db.flush()

<<<<<<< HEAD
            # FIX #4: req.discount_amount so'rov vaqtidagi plan narxidan hisoblangan.
            # Bu qiymat payment da saqlanadi (narx keyinchalik o'zgarishi mumkin).
=======
            # Chegirma hisobga olingan to'lov
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            final_price = max(0.0, plan.price - req.discount_amount)

            payment = Payment(
                user_id=req.user_id,
                subscription_id=subscription.id,
                plan_id=plan.id,
                amount=final_price,
                original_amount=req.original_amount or plan.price,
                currency=plan.currency,
                status=PaymentStatus.COMPLETED,
                provider=PaymentProvider.MANUAL,
                description=f"Admin tasdiqlagan to'lov: {plan.name}",
                promo_code_id=req.promo_code_id,
                discount_amount=req.discount_amount,
                paid_at=now,
            )
            self.db.add(payment)
<<<<<<< HEAD
            await self.db.flush()
            req.subscription_id = subscription.id

            # FIX #2/#4: _apply_promo endi discount_amount ni argument sifatida oladi.
            # Bu PromoCodeUsage.discount_amount va payment.discount_amount ni bir-biriga muvofiq saqlaydi.
            if req.promo_code_id:
                promo_res = await self.db.execute(
                    select(PromoCode).where(PromoCode.id == req.promo_code_id)
                )
                promo = promo_res.scalar_one_or_none()
                if promo:
                    await self._apply_promo(
                        promo,
                        req.user_id,
                        req.discount_amount,  # so'rov vaqtidagi hisoblangan qiymat
                        payment_id=payment.id,
                        request_id=req.id,
                    )

            await self._activate_user_tier(req.user_id, plan, end_date)
=======
            req.subscription_id = subscription.id

            # ── Foydalanuvchi tierini yangilash ──────────────────────────
            user_result = await self.db.execute(
                select(User).where(User.id == req.user_id)
            )
            user_obj = user_result.scalar_one_or_none()
            if user_obj:
                user_obj.subscription_tier = _resolve_tier(plan)
                user_obj.subscription_tier_expires_at = end_date
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        else:  # reject
            req.status = SubscriptionRequestStatus.REJECTED
            req.rejection_reason = data.rejection_reason

        await self.db.commit()
        await self.db.refresh(req)
<<<<<<< HEAD

        # ── Email va notification yuborish ────────────────────────────────────
        try:
            notification_service = NotificationService(self.db)

            if data.action == "approve":
                # Approve: subscription email + notification
                await notification_service.send(
                    user_id=req.user_id,
                    title="Subscription faollashtirildi",
                    message=f'"{plan.name}" subscriptioningiz tasdiqlandi va faollashtirildi.',
                    type=NotificationType.SUBSCRIPTION,
                    data={
                        "subscription_id": str(subscription.id),
                        "status": "approved",
                    },
                )
                if user and user.email:
                    await send_subscription_email(
                        user.email, user.full_name, plan, subscription
                    )
            else:
                # Reject: faqat notification (sabab bilan)
                plan_name = req.plan.name if req.plan else "Subscription"
                reject_msg = f'"{plan_name}" subscriptioningiz so\'rovi rad etildi.'
                if data.rejection_reason:
                    reject_msg += f" Sabab: {data.rejection_reason}"
                await notification_service.send(
                    user_id=req.user_id,
                    title="Subscription so'rovi rad etildi",
                    message=reject_msg,
                    type=NotificationType.SUBSCRIPTION,
                    data={"request_id": str(req.id), "status": "rejected"},
                )
        except Exception as e:
            logger.warning("Review notification/email failed: %s", e)

=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return req

    async def get_request_by_id(
        self, request_id: uuid.UUID
    ) -> Optional[SubscriptionRequest]:
        result = await self.db.execute(
            select(SubscriptionRequest)
            .options(selectinload(SubscriptionRequest.plan))
            .where(SubscriptionRequest.id == request_id)
        )
        return result.scalar_one_or_none()

    # ════════════════════════════════════════════════════════════════
    # PAYMENTS
    # ════════════════════════════════════════════════════════════════

    async def get_payments(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        size: int = 20,
        status: Optional[PaymentStatus] = None,
    ) -> dict:
        stmt = select(Payment).where(Payment.user_id == user_id)
        if status:
            stmt = stmt.where(Payment.status == status)
        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()
        stmt = (
            stmt.order_by(Payment.created_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        payments = (await self.db.execute(stmt)).scalars().all()
        return {
            "items": payments,
            "total": total,
            "page": page,
            "size": size,
            "pages": math.ceil(total / size) if total else 0,
        }

    async def get_payment_by_id(
        self,
        payment_id: uuid.UUID,
        user_id: Optional[uuid.UUID] = None,
    ) -> Optional[Payment]:
        stmt = select(Payment).where(Payment.id == payment_id)
        if user_id:
            stmt = stmt.where(Payment.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def confirm_payment(self, payment_id: uuid.UUID) -> Payment:
        payment = await self.get_payment_by_id(payment_id)
        if not payment:
            raise ValueError("To'lov topilmadi")
        if payment.status == PaymentStatus.COMPLETED:
            raise ValueError("To'lov allaqachon tasdiqlangan")

        payment.status = PaymentStatus.COMPLETED
        payment.paid_at = self._now()
        payment.updated_at = self._now()

        if payment.subscription_id:
            sub_result = await self.db.execute(
<<<<<<< HEAD
                select(Subscription)
                .options(selectinload(Subscription.plan))
                .where(Subscription.id == payment.subscription_id)
            )
            sub = sub_result.scalar_one_or_none()
            if sub:
                if sub.status != SubscriptionStatus.ACTIVE:
                    sub.status = SubscriptionStatus.ACTIVE
                    sub.updated_at = self._now()
                if sub.plan:
                    if payment.promo_code_id:
                        usage_res = await self.db.execute(
                            select(PromoCodeUsage).where(
                                PromoCodeUsage.payment_id == payment.id
                            )
                        )
                        if not usage_res.scalar_one_or_none():
                            promo_res = await self.db.execute(
                                select(PromoCode).where(
                                    PromoCode.id == payment.promo_code_id
                                )
                            )
                            promo = promo_res.scalar_one_or_none()
                            if promo:
                                # FIX #2: _apply_promo endi discount_amount ni argument sifatida oladi.
                                # payment.discount_amount payment yaratilganida hisoblangan va saqlangan qiymat.
                                await self._apply_promo(
                                    promo,
                                    payment.user_id,
                                    payment.discount_amount,
                                    payment_id=payment.id,
                                )
                    await self._activate_user_tier(sub.user_id, sub.plan, sub.end_date)
=======
                select(Subscription).where(Subscription.id == payment.subscription_id)
            )
            sub = sub_result.scalar_one_or_none()
            if sub and sub.status != SubscriptionStatus.ACTIVE:
                sub.status = SubscriptionStatus.ACTIVE
                sub.updated_at = self._now()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        await self.db.commit()
        await self.db.refresh(payment)
        return payment

<<<<<<< HEAD
    async def update_payment(self, payment_id: uuid.UUID, data: dict) -> Payment:
        payment = await self.get_payment_by_id(payment_id)
        if not payment:
            raise ValueError("To'lov topilmadi")
        for field, value in data.items():
            if hasattr(payment, field) and field not in ["id", "created_at"]:
                setattr(payment, field, value)
        payment.updated_at = self._now()
        await self.db.commit()
        await self.db.refresh(payment)
        return payment

    async def delete_payment(self, payment_id: uuid.UUID) -> None:
        payment = await self.get_payment_by_id(payment_id)
        if not payment:
            raise ValueError("To'lov topilmadi")
        await self.db.delete(payment)
        await self.db.commit()

    async def get_all_payments(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[PaymentStatus] = None,
    ) -> dict:
        stmt = select(Payment).order_by(Payment.created_at.desc())
        if status:
            stmt = stmt.where(Payment.status == status)
        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()
        items = (
            (await self.db.execute(stmt.offset((page - 1) * size).limit(size)))
            .scalars()
            .all()
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size,
            "pages": math.ceil(total / size) if total else 0,
        }

=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def create_manual_payment(self, data: ManualPaymentCreate) -> Payment:
        plan = await self.get_plan_by_slug(data.plan_slug)
        if not plan:
            raise ValueError("Plan topilmadi")
<<<<<<< HEAD

        now = self._now()
        end_date = self._calc_end_date(plan, now)

        active = await self.get_active_subscription(data.user_id)
        if active:
            active.status = SubscriptionStatus.CANCELLED
            active.cancelled_at = now
            active.cancel_reason = "Manual payment orqali yangi plan berildi"
            active.updated_at = now

        subscription = Subscription(
            user_id=data.user_id,
            plan_id=plan.id,
            status=SubscriptionStatus.ACTIVE,
            start_date=now,
            end_date=end_date,
            auto_renew=False,
        )
        self.db.add(subscription)
        await self.db.flush()

        payment = Payment(
            user_id=data.user_id,
            subscription_id=subscription.id,
=======
        payment = Payment(
            user_id=data.user_id,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            plan_id=plan.id,
            amount=data.amount,
            original_amount=data.amount,
            currency=data.currency,
            status=PaymentStatus.COMPLETED,
            provider=PaymentProvider.MANUAL,
            description=data.description or f"Manual: {plan.name}",
<<<<<<< HEAD
            paid_at=now,
        )
        self.db.add(payment)
        await self.db.flush()

        await self._activate_user_tier(data.user_id, plan, end_date)

        await self.db.commit()
        await self.db.refresh(payment)
        return payment

    # ════════════════════════════════════════════════════════════════
    # ADMIN: SUBSCRIPTION CRUD
    # ════════════════════════════════════════════════════════════════

    async def update_subscription(
        self,
        subscription_id: uuid.UUID,
        data: dict,
    ) -> Subscription:
        result = await self.db.execute(
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(Subscription.id == subscription_id)
        )
        sub = result.scalar_one_or_none()
        if not sub:
            raise ValueError("Subscription topilmadi")

        allowed_fields = {"status", "auto_renew", "end_date", "cancel_reason"}
        old_status = sub.status
        for field, value in data.items():
            if field in allowed_fields and hasattr(sub, field):
                setattr(sub, field, value)

        new_status = sub.status
        if (
            old_status != SubscriptionStatus.CANCELLED
            and new_status == SubscriptionStatus.CANCELLED
        ):
            await self._deactivate_user_tier(sub.user_id)

        sub.updated_at = self._now()
        await self.db.commit()
        await self.db.refresh(sub)
        await self.db.refresh(sub, attribute_names=["plan"])
        return sub

    async def delete_subscription(self, subscription_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(Subscription).where(Subscription.id == subscription_id)
        )
        sub = result.scalar_one_or_none()
        if not sub:
            raise ValueError("Subscription topilmadi")

        if sub.status in (SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL):
            await self._deactivate_user_tier(sub.user_id)

        await self.db.delete(sub)
        await self.db.commit()

    async def delete_subscription_request(self, request_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(SubscriptionRequest).where(SubscriptionRequest.id == request_id)
        )
        req = result.scalar_one_or_none()
        if not req:
            raise ValueError("Subscription request topilmadi")
        await self.db.delete(req)
        await self.db.commit()
=======
            paid_at=self._now(),
        )
        self.db.add(payment)
        await self.db.commit()
        await self.db.refresh(payment)
        return payment
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
