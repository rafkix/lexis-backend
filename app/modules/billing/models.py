# app/modules/billing/models.py
import uuid
import enum
<<<<<<< HEAD
from datetime import datetime, timezone


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

=======
from datetime import datetime
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Float,
    Text,
    Enum,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.database import Base, UUIDType


# ─── Enums ────────────────────────────────────────────────────────────────────
class PlanInterval(str, enum.Enum):
<<<<<<< HEAD
    DAILY = "daily"
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    MONTHLY = "monthly"
    YEARLY = "yearly"
    LIFETIME = "lifetime"


class SubscriptionStatus(str, enum.Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class PaymentProvider(str, enum.Enum):
    CLICK = "click"
    PAYME = "payme"
    UZUM = "uzum"
    STRIPE = "stripe"
    MANUAL = "manual"


class SubscriptionRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
<<<<<<< HEAD
    CANCELLED = "cancelled"
    COMPLETED = "completed"  # Legacy value — bazada mavjud eski qiymat (APPROVED ga teng)


class DiscountType(str, enum.Enum):
    FIXED = "fixed"  # Belgilangan miqdor discountsi (masalan 50 000 UZS)
    PERCENT = "percent"  # Foiz discountsi (masalan 20%)
=======


class DiscountType(str, enum.Enum):
    FIXED = "fixed"  # Belgilangan miqdor chegirmasi (masalan 50 000 UZS)
    PERCENT = "percent"  # Foiz chegirmasi (masalan 20%)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


# ─── Models ───────────────────────────────────────────────────────────────────
class Plan(Base):
    __tablename__ = "plans"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0.0)
    currency = Column(String(10), nullable=False, default="UZS")
    interval = Column(Enum(PlanInterval), nullable=False, default=PlanInterval.MONTHLY)
    interval_count = Column(Integer, nullable=False, default=1)
    trial_days = Column(Integer, nullable=False, default=0)
    features = Column(JSON, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    is_featured = Column(Boolean, nullable=False, default=False)
<<<<<<< HEAD
    # is_popular is an alias for is_featured — exposed in PlanOut for frontend compatibility
    sort_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=_utcnow)
    updated_at = Column(DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
=======
    sort_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    subscriptions = relationship("Subscription", back_populates="plan")
    subscription_requests = relationship("SubscriptionRequest", back_populates="plan")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUIDType, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    plan_id = Column(UUIDType, ForeignKey("plans.id"), nullable=False)
    status = Column(
        Enum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.ACTIVE
    )
<<<<<<< HEAD
    start_date = Column(DateTime, nullable=False, default=_utcnow)
=======
    start_date = Column(DateTime, nullable=False, default=datetime.utcnow)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    end_date = Column(DateTime, nullable=True)
    trial_end_date = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancel_reason = Column(String(500), nullable=True)
    auto_renew = Column(Boolean, nullable=False, default=True)
    meta = Column(JSON, nullable=True)
<<<<<<< HEAD
    created_at = Column(DateTime, nullable=False, default=_utcnow)
    updated_at = Column(DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
=======
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    user = relationship("User", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")
    payments = relationship("Payment", back_populates="subscription")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUIDType, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    subscription_id = Column(UUIDType, ForeignKey("subscriptions.id"), nullable=True)
    plan_id = Column(UUIDType, ForeignKey("plans.id"), nullable=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="UZS")
    status = Column(Enum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    provider = Column(
        Enum(PaymentProvider), nullable=False, default=PaymentProvider.MANUAL
    )
    provider_payment_id = Column(String(255), nullable=True, index=True)
    provider_data = Column(JSON, nullable=True)
    description = Column(Text, nullable=True)
    paid_at = Column(DateTime, nullable=True)
    refunded_at = Column(DateTime, nullable=True)
<<<<<<< HEAD
    # Promo code discount
    promo_code_id = Column(UUIDType, ForeignKey("promo_codes.id"), nullable=True)
    discount_amount = Column(Float, nullable=False, default=0.0)
    original_amount = Column(Float, nullable=True)  # Original price before discount
    created_at = Column(DateTime, nullable=False, default=_utcnow)
    updated_at = Column(DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
=======
    # Promo code chegirmasi
    promo_code_id = Column(UUIDType, ForeignKey("promo_codes.id"), nullable=True)
    discount_amount = Column(Float, nullable=False, default=0.0)
    original_amount = Column(Float, nullable=True)  # chegirmadan oldingi narx
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    user = relationship("User", back_populates="payments")
    subscription = relationship("Subscription", back_populates="payments")
    plan = relationship("Plan")
    promo_code = relationship("PromoCode", back_populates="payments")


class SubscriptionRequest(Base):
    """
    User selects a plan, uploads a payment screenshot,
    and waits for admin to approve/reject.
    On approval a real Subscription + Payment are created automatically.
    """

    __tablename__ = "subscription_requests"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUIDType, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    plan_id = Column(UUIDType, ForeignKey("plans.id"), nullable=False)
    screenshot_url = Column(String(500), nullable=False)
    note = Column(Text, nullable=True)
    status = Column(
        Enum(SubscriptionRequestStatus),
        nullable=False,
        default=SubscriptionRequestStatus.PENDING,
    )
<<<<<<< HEAD
    # Promo code (optional)
=======
    # Promo code (ixtiyoriy)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    promo_code_id = Column(UUIDType, ForeignKey("promo_codes.id"), nullable=True)
    discount_amount = Column(Float, nullable=False, default=0.0)
    original_amount = Column(Float, nullable=True)

    # Admin fields
    reviewed_by = Column(UUIDType, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    rejection_reason = Column(String(500), nullable=True)
    subscription_id = Column(UUIDType, ForeignKey("subscriptions.id"), nullable=True)

<<<<<<< HEAD
    created_at = Column(DateTime, nullable=False, default=_utcnow)
    updated_at = Column(DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
=======
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    user = relationship(
        "User", foreign_keys=[user_id], back_populates="subscription_requests"
    )
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    plan = relationship("Plan", back_populates="subscription_requests")
    subscription = relationship("Subscription")
    promo_code = relationship("PromoCode", back_populates="subscription_requests")


# ─── PromoCode ────────────────────────────────────────────────────────────────
class PromoCode(Base):
    """
<<<<<<< HEAD
    Promo codes: provide a percentage or fixed amount discount.
    Created by admin, used by users during subscription or request.
=======
    Promo kodlar: foiz yoki belgilangan miqdor chegirma beradi.
    Admin tomonidan yaratiladi, user subscribe/request paytida ishlatadi.
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    """

    __tablename__ = "promo_codes"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)

    discount_type = Column(
        Enum(DiscountType), nullable=False, default=DiscountType.PERCENT
    )
<<<<<<< HEAD
    # PERCENT → 0–100 value, FIXED → amount in UZS
    discount_value = Column(Float, nullable=False)

    # Which plans it applies to (NULL = all plans)
    plan_id = Column(UUIDType, ForeignKey("plans.id"), nullable=True)

    # Usage limit (NULL = unlimited)
    max_uses = Column(Integer, nullable=True)
    uses_count = Column(Integer, nullable=False, default=0)

    # One use per user (if True)
    one_per_user = Column(Boolean, nullable=False, default=True)

    # Validity period
    valid_from = Column(DateTime, nullable=False, default=_utcnow)
    valid_until = Column(DateTime, nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=_utcnow)
    updated_at = Column(DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
=======
    # PERCENT → 0–100 qiymat, FIXED → UZS miqdori
    discount_value = Column(Float, nullable=False)

    # Qaysi planlarga tegishli (NULL = barcha planlarga)
    plan_id = Column(UUIDType, ForeignKey("plans.id"), nullable=True)

    # Foydalanish limiti (NULL = cheksiz)
    max_uses = Column(Integer, nullable=True)
    uses_count = Column(Integer, nullable=False, default=0)

    # Bir foydalanuvchi bir marta ishlatishi (True bo'lsa)
    one_per_user = Column(Boolean, nullable=False, default=True)

    # Amal qilish muddati
    valid_from = Column(DateTime, nullable=False, default=datetime.utcnow)
    valid_until = Column(DateTime, nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    plan = relationship("Plan")
    usages = relationship("PromoCodeUsage", back_populates="promo_code")
    payments = relationship("Payment", back_populates="promo_code")
    subscription_requests = relationship(
        "SubscriptionRequest", back_populates="promo_code"
    )


class PromoCodeUsage(Base):
    """
<<<<<<< HEAD
    Tracks each user's usage of a promo code.
=======
    Har bir foydalanuvchi promo kodni ishlatganini track qiladi.
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    """

    __tablename__ = "promo_code_usages"
    __table_args__ = (
        UniqueConstraint("promo_code_id", "user_id", name="uq_promo_user"),
    )

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    promo_code_id = Column(
        UUIDType, ForeignKey("promo_codes.id", ondelete="CASCADE"), nullable=False
    )
    user_id = Column(
        UUIDType, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
<<<<<<< HEAD
    # which payment or request consumed this promo code
=======
    # Qaysi payment yoki request orqali ishlatilgan
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    payment_id = Column(UUIDType, ForeignKey("payments.id"), nullable=True)
    subscription_request_id = Column(
        UUIDType, ForeignKey("subscription_requests.id"), nullable=True
    )
    discount_amount = Column(Float, nullable=False, default=0.0)
<<<<<<< HEAD
    used_at = Column(DateTime, nullable=False, default=_utcnow)

    promo_code = relationship("PromoCode", back_populates="usages")
=======
    used_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    promo_code = relationship("PromoCode", back_populates="usages")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
