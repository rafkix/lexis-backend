import asyncio
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.billing.models import (
    Subscription,
    SubscriptionStatus,
)
from app.modules.auth.models import User
from app.modules.notifications.service import NotificationService
from app.modules.notifications.models import Notification, NotificationType
from app.modules.quota.service import QuotaService as _QuotaService
from app.modules.billing.email_templates import (
    send_subscription_expired_email,
    send_subscription_warning_email,
)


async def check_subscription_expiry(db: AsyncSession) -> dict:
    """
    Background task to check for:
    1. Expired subscriptions (update status to EXPIRED)
    2. Subscriptions expiring in 1 day (send warning)
    3. Subscriptions expiring in 3 days (send warning)
    """
    now = datetime.now(timezone.utc)
    notification_service = NotificationService(db)

    results = {
        "expired": 0,
        "warning_1day": 0,
        "warning_3day": 0,
    }

    # 1. Find and process expired subscriptions
    expired_stmt = select(Subscription).where(
        and_(
            Subscription.status.in_(
                [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL]
            ),
            Subscription.end_date.isnot(None),
            Subscription.end_date <= now,
        )
    )
    expired_result = await db.execute(expired_stmt)
    expired_subs = list(expired_result.scalars().all())

    for sub in expired_subs:
        sub.status = SubscriptionStatus.EXPIRED
        sub.updated_at = now

        # Update user tier to FREE
        user_result = await db.execute(select(User).where(User.id == sub.user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.subscription_tier = "FREE"
            user.subscription_tier_expires_at = None

        # ── Quota reset: FREE ga qaytganda ────────────────────
        try:
            await _QuotaService.admin_reset_user(db, sub.user_id, "FREE")
        except Exception as e:
            print(f"Failed to reset quota on expiry: {e}")

        # Send expiration notification
        await notification_service.send(
            user_id=sub.user_id,
            title="Subscription expired",
            message=f'Your "{sub.plan.name if sub.plan else "subscription"}" has expired. To continue using all features, please purchase a new subscription.',
            type=NotificationType.SUBSCRIPTION,
            data={"subscription_id": str(sub.id), "status": "expired"},
        )

        # Send email
        if user and user.email:
            await send_subscription_expired_email(user.email, user.full_name, sub)

        results["expired"] += 1

    # 2. Find subscriptions expiring in 1 day (warning)
    one_day_later = now + timedelta(days=1)
    one_day_warning_stmt = select(Subscription).where(
        and_(
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.end_date.isnot(None),
            Subscription.end_date > now,
            Subscription.end_date <= one_day_later,
        )
    )
    one_day_result = await db.execute(one_day_warning_stmt)
    one_day_subs = list(one_day_result.scalars().all())

    for sub in one_day_subs:
        # Check if we already sent a 1-day warning (using notification data)
        notif_check = await db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == sub.user_id,
                    Notification.type == NotificationType.SUBSCRIPTION,
                    Notification.data.contains(
                        {"subscription_id": str(sub.id), "warning": "1_day"}
                    ),
                )
            )
        )
        if not notif_check.scalar_one_or_none():
            user_result = await db.execute(select(User).where(User.id == sub.user_id))
            user = user_result.scalar_one_or_none()

            await notification_service.send(
                user_id=sub.user_id,
                title="Subscription expires in 1 day",
                message=f'Attention! Your "{sub.plan.name if sub.plan else "subscription"}" will expire in 24 hours.',
                type=NotificationType.SUBSCRIPTION,
                data={"subscription_id": str(sub.id), "warning": "1_day"},
            )

            if user and user.email:
                await send_subscription_warning_email(
                    user.email, user.full_name, sub, 1
                )

            results["warning_1day"] += 1

    # 3. Find subscriptions expiring in 3 days (warning)
    three_days_later = now + timedelta(days=3)
    three_day_warning_stmt = select(Subscription).where(
        and_(
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.end_date.isnot(None),
            Subscription.end_date > now,
            Subscription.end_date <= three_days_later,
        )
    )
    three_day_result = await db.execute(three_day_warning_stmt)
    three_day_subs = list(three_day_result.scalars().all())

    for sub in three_day_subs:
        # Check if we already sent a 3-day warning
        notif_check = await db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == sub.user_id,
                    Notification.type == NotificationType.SUBSCRIPTION,
                    Notification.data.contains(
                        {"subscription_id": str(sub.id), "warning": "3_days"}
                    ),
                )
            )
        )
        if not notif_check.scalar_one_or_none():
            user_result = await db.execute(select(User).where(User.id == sub.user_id))
            user = user_result.scalar_one_or_none()

            await notification_service.send(
                user_id=sub.user_id,
                title="Subscription expires in 3 days",
                message=f'Your "{sub.plan.name if sub.plan else "subscription"}" will expire in 3 days. Don\'t forget to renew!',
                type=NotificationType.SUBSCRIPTION,
                data={"subscription_id": str(sub.id), "warning": "3_days"},
            )

            if user and user.email:
                await send_subscription_warning_email(
                    user.email, user.full_name, sub, 3
                )

            results["warning_3day"] += 1

    await db.commit()
    return results


async def reset_weekly_quotas(db: AsyncSession) -> int:
    """
    Resets all expired user quotas.
    QuotaService.reset_expired() — resets rows where resets_at <= now.
    """
    try:
        count = await _QuotaService.reset_expired(db)
        print(f"[Quota] Haftalik reset: {count} ta quota yangilandi.")
        return count
    except Exception as e:
        print(f"[Quota] Haftalik reset xatosi: {e}")
        return 0


async def run_subscription_checker(db: AsyncSession, interval_seconds: int = 3600):
    """
    Har soatda ishga tushadi:
    - Subscription muddatlarini tekshiradi (expire / warning)
    - Resets expired weekly quotas
    Default: har soat (3600 soniya)
    """
    while True:
        try:
            # 1. Check subscription expiry
            results = await check_subscription_expiry(db)
            print(f"[Billing] Subscription check: {results}")
        except Exception as e:
            print(f"[Billing] Subscription checker xatosi: {e}")

        try:
            # 2. Haftalik quota reset (resets_at o'tganlarni nollashtiradi)
            await reset_weekly_quotas(db)
        except Exception as e:
            print(f"[Quota] reset_weekly_quotas xatosi: {e}")

        await asyncio.sleep(interval_seconds)
