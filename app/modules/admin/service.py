import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.auth.models import User, Role
from app.core.email import send_email
from app.modules.email_templates.templates import account_deletion_html
from app.modules.billing.models import (
    PromoCode,
    Subscription,
    Payment,
    SubscriptionStatus,
)
from app.modules.notifications.models import Notification, NotificationType
from app.modules.notifications.service import NotificationService
from app.modules.notifications.ad_service import AdService
from app.modules.exam.models import Exam, ExamRegistration
from app.modules.ielts_reading.models import ReadingTest, ReadingAttempt
from app.modules.location.models import Region, District, Village
from app.modules.location.schemas import (
    RegionListSchema,
    DistrictListSchema,
    VillageListSchema,
    RegionCreateSchema,
    DistrictCreateSchema,
    VillageCreateSchema,
)


class AdminService:
    """Comprehensive admin service for managing all system resources"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.notification_service = NotificationService(db)
        self.ad_service = AdService(db)

    # =====================
    # USER MANAGEMENT
    # =====================

    async def get_all_users(
        self,
        page: int = 1,
        size: int = 20,
        search: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get all users with filters"""
        stmt = select(User).options(selectinload(User.roles))

        if search:
            stmt = stmt.where(
                or_(
                    User.email.contains(search),
                    User.full_name.contains(search),
                    User.username.contains(search),
                )
            )

        if status:
            stmt = stmt.where(User.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(User.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        users = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(u.id),
                    "public_id": u.public_id,
                    "full_name": u.full_name,
                    "email": u.email,
                    "username": u.username,
                    "phone": u.phone,
                    "status": u.status,
                    "is_active": u.is_active,
                    "roles": [r.name for r in u.roles],
                    "subscription_tier": u.subscription_tier,
                    "last_login_at": u.last_login_at,
                    "created_at": u.created_at,
                }
                for u in users
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    async def get_user_details(self, user_id: uuid.UUID) -> Optional[Dict[str, Any]]:
        """Get detailed user information"""
        result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.roles),
                selectinload(User.subscriptions),
                selectinload(User.payments),
                selectinload(User.notifications),
            )
            .where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return None

        return {
            "id": str(user.id),
            "public_id": user.public_id,
            "full_name": user.full_name,
            "email": user.email,
            "username": user.username,
            "phone": user.phone,
            "status": user.status,
            "is_active": user.is_active,
            "roles": [{"id": r.id, "name": r.name} for r in user.roles],
            "subscription_tier": user.subscription_tier,
            "subscription_tier_expires_at": user.subscription_tier_expires_at,
            "last_login_at": user.last_login_at,
            "created_at": user.created_at,
            "subscriptions_count": len(user.subscriptions) if user.subscriptions else 0,
            "payments_count": len(user.payments) if user.payments else 0,
            "notifications_count": len(user.notifications) if user.notifications else 0,
        }

    async def update_user_status(self, user_id: uuid.UUID, new_status: str) -> bool:
        """Update user status"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            return False

        user.status = new_status
        user.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        return True

    async def update_user_roles(
        self, user_id: uuid.UUID, role_names: List[str]
    ) -> bool:
        """Update user roles"""
        result = await self.db.execute(
            select(User).options(selectinload(User.roles)).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return False

        roles_result = await self.db.execute(
            select(Role).where(Role.name.in_(role_names))
        )
        roles = list(roles_result.scalars().all())

        user.roles = roles
        await self.db.commit()
        return True

    async def delete_user(self, user_id: uuid.UUID) -> bool:
        """Delete a user — sends a notification email, then removes the account."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            return False

        # O'chirishdan oldin email yuborish
        if user.email:
            try:
                from app.core.email import _wrap  # noqa: F401

                html = account_deletion_html(user.full_name if user.full_name else "")
                from app.core.email import _wrap as wrap_email

                await send_email(
                    to=user.email,
                    subject="Lexis — your account has been deleted",
                    body=wrap_email(html),
                )
            except Exception as e:
                import logging

                logging.getLogger(__name__).warning(
                    "Could not send account-deletion email to %s: %s", user.email, e
                )

        await self.db.delete(user)
        await self.db.commit()
        return True

    # =====================
    # NOTIFICATION MANAGEMENT
    # =====================

    async def send_notification_to_user(
        self,
        user_id: uuid.UUID,
        title: str,
        message: str,
        notif_type: str = "INFO",
        data: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """Send notification to a specific user"""
        try:
            notification = await self.notification_service.send(
                user_id=user_id,
                title=title,
                message=message,
                type=NotificationType(notif_type),
                data=data,
            )
            return {"success": True, "notification_id": str(notification.id)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def broadcast_notification(
        self,
        title: str,
        message: str,
        notif_type: str = "INFO",
        user_ids: Optional[List[uuid.UUID]] = None,
        data: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """Broadcast notification to users"""
        try:
            count = await self.notification_service.broadcast(
                data={
                    "title": title,
                    "message": message,
                    "type": notif_type,
                    "data": data,
                },
                user_ids=user_ids,
            )
            return {"success": True, "sent_count": count}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_notification_settings(self, user_id: uuid.UUID) -> Optional[Dict]:
        """Get notification settings for a user"""
        settings = await self.notification_service.get_or_create_settings(user_id)
        return {
            "user_id": str(settings.user_id),
            "email_enabled": settings.email_enabled,
            "telegram_enabled": settings.telegram_enabled,
            "sms_enabled": settings.sms_enabled,
            "push_enabled": settings.push_enabled,
            "payment_notifications": settings.payment_notifications,
            "subscription_notifications": settings.subscription_notifications,
            "security_notifications": settings.security_notifications,
            "marketing_notifications": settings.marketing_notifications,
        }

    async def update_notification_settings(
        self, user_id: uuid.UUID, settings_data: Dict
    ) -> bool:
        """Update notification settings for a user"""
        try:
            await self.notification_service.update_settings(
                user_id=user_id,
                data=settings_data,
            )
            return True
        except Exception as e:
            print(f"Error updating notification settings: {e}")
            return False

    # =====================
    # ADS MANAGEMENT
    # =====================

    async def send_ad_to_users(
        self,
        user_ids: List[uuid.UUID],
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
        send_email: bool = True,
        send_telegram: bool = True,
    ) -> Dict[str, Any]:
        """Send advertisement to specific users"""
        success_count = 0
        failed_count = 0
        results = []

        for user_id in user_ids:
            # Get user info
            user_result = await self.db.execute(select(User).where(User.id == user_id))
            user = user_result.scalar_one_or_none()

            if not user:
                failed_count += 1
                continue

            # Send in-app notification
            notif_result = await self.send_notification_to_user(
                user_id=user_id,
                title=f"📢 {ad_title}",
                message=ad_content,
                notif_type="ADS",
                data={"ad_url": ad_url} if ad_url else None,
            )

            # Send email if enabled
            if send_email and user.email:
                email_result = await self.ad_service.send_email_ad(
                    to_email=user.email,
                    ad_title=ad_title,
                    ad_content=ad_content,
                    ad_url=ad_url,
                )

            # Send Telegram if enabled
            if send_telegram and user.telegram_id:
                telegram_result = await self.ad_service.send_telegram_ad(
                    chat_id=user.telegram_id,
                    ad_title=ad_title,
                    ad_content=ad_content,
                    ad_url=ad_url,
                )

            if notif_result["success"]:
                success_count += 1
            else:
                failed_count += 1

            results.append(
                {
                    "user_id": str(user_id),
                    "email": user.email,
                    "success": notif_result["success"],
                }
            )

        return {
            "success": True,
            "sent": success_count,
            "failed": failed_count,
            "total": len(user_ids),
            "details": results,
        }

    async def broadcast_ad(
        self,
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
        send_email: bool = True,
        send_telegram: bool = True,
    ) -> Dict[str, Any]:
        """Broadcast advertisement to all users"""
        result = await self.db.execute(select(User.id))
        user_ids = [row[0] for row in result.all()]

        return await self.send_ad_to_users(
            user_ids=user_ids,
            ad_title=ad_title,
            ad_content=ad_content,
            ad_url=ad_url,
            send_email=send_email,
            send_telegram=send_telegram,
        )

    # =====================
    # VIDEO NOTIFICATIONS
    # =====================

    async def send_video_notification(
        self,
        user_ids: List[uuid.UUID],
        video_title: str,
        video_url: str,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send video notification to users"""
        success_count = 0
        failed_count = 0

        for user_id in user_ids:
            result = await self.ad_service.send_video_notification(
                user_id=str(user_id),
                video_title=video_title,
                video_url=video_url,
                description=description,
            )

            if result["success"]:
                success_count += 1
            else:
                failed_count += 1

        return {
            "success": True,
            "sent": success_count,
            "failed": failed_count,
            "total": len(user_ids),
        }

    # =====================
    # SYSTEM STATISTICS
    # =====================

    async def get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics"""
        # User stats
        total_users = (
            await self.db.execute(select(func.count()).select_from(User))
        ).scalar_one()

        active_users = (
            await self.db.execute(
                select(func.count()).select_from(User).where(User.status == "active")
            )
        ).scalar_one()

        # Subscription stats
        active_subs = (
            await self.db.execute(
                select(func.count())
                .select_from(Subscription)
                .where(
                    Subscription.status.in_(
                        [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL]
                    )
                )
            )
        ).scalar_one()

        # Payment stats
        total_payments = (
            await self.db.execute(select(func.count()).select_from(Payment))
        ).scalar_one()

        total_revenue = (
            await self.db.execute(
                select(func.sum(Payment.amount))
                .select_from(Payment)
                .where(Payment.status == "completed")
            )
        ).scalar_one() or 0

        # Notification stats
        total_notifs = (
            await self.db.execute(select(func.count()).select_from(Notification))
        ).scalar_one()

        unread_notifs = (
            await self.db.execute(
                select(func.count())
                .select_from(Notification)
                .where(Notification.is_read == False)
            )
        ).scalar_one()

        # Exam stats
        total_exams = (
            await self.db.execute(select(func.count()).select_from(Exam))
        ).scalar_one()

        total_registrations = (
            await self.db.execute(select(func.count()).select_from(ExamRegistration))
        ).scalar_one()

        return {
            "users": {
                "total": total_users,
                "active": active_users,
                "inactive": total_users - active_users,
            },
            "subscriptions": {
                "active": active_subs,
            },
            "payments": {
                "total": total_payments,
                "total_revenue": float(total_revenue),
            },
            "notifications": {
                "total": total_notifs,
                "unread": unread_notifs,
            },
            "exams": {
                "total_exams": total_exams,
                "total_registrations": total_registrations,
            },
        }

    # =====================
    # LOGS & AUDIT
    # =====================

    async def get_login_logs(
        self,
        page: int = 1,
        size: int = 20,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get authentication logs"""
        from app.modules.auth.models import AuthLog

        stmt = select(AuthLog)

        if user_id:
            stmt = stmt.where(AuthLog.user_id == user_id)
        if action:
            stmt = stmt.where(AuthLog.action == action)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(AuthLog.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        logs = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": log.id,
                    "user_id": str(log.user_id) if log.user_id else None,
                    "action": log.action,
                    "ip_address": log.ip_address,
                    "user_agent": log.user_agent,
                    "status": log.status,
                    "error_message": log.error_message,
                    "created_at": log.created_at,
                }
                for log in logs
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    # Add to the end of app/modules/admin/service.py

    # =====================
    # USER DASHBOARD STATS
    # =====================

    async def get_user_dashboard(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """Get comprehensive dashboard stats for a user"""

        # Get user
        user_result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.subscriptions),
                selectinload(User.payments),
            )
            .where(User.id == user_id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            return None

        # Test stats
        test_result = await self.db.execute(
            select(func.count())
            .select_from(ReadingAttempt)
            .where(ReadingAttempt.user_id == user_id)
        )
        total_tests = test_result.scalar_one()

        completed_tests_result = await self.db.execute(
            select(func.count())
            .select_from(ReadingAttempt)
            .where(
                and_(
                    ReadingAttempt.user_id == user_id,
                    ReadingAttempt.is_completed == True,
                )
            )
        )
        completed_tests = completed_tests_result.scalar_one()

        # Exam registrations
        exam_reg_result = await self.db.execute(
            select(func.count())
            .select_from(ExamRegistration)
            .where(ExamRegistration.email == user.email)
        )
        exam_registrations = exam_reg_result.scalar_one()

        # Active subscriptions
        active_sub_result = await self.db.execute(
            select(func.count())
            .select_from(Subscription)
            .where(
                and_(
                    Subscription.user_id == user_id,
                    Subscription.status.in_(["active", "trial"]),
                )
            )
        )
        active_subs = active_sub_result.scalar_one()

        # Total spent
        total_spent_result = await self.db.execute(
            select(func.sum(Payment.amount))
            .select_from(Payment)
            .where(and_(Payment.user_id == user_id, Payment.status == "completed"))
        )
        total_spent = total_spent_result.scalar_one() or 0.0

        # Recent activity
        recent_tests = await self.db.execute(
            select(ReadingAttempt)
            .where(ReadingAttempt.user_id == user_id)
            .order_by(ReadingAttempt.started_at.desc())
            .limit(5)
        )
        recent_activity = list(recent_tests.scalars().all())

        return {
            "user": {
                "id": str(user.id),
                "full_name": user.full_name,
                "email": user.email,
                "status": user.status,
                "subscription_tier": user.subscription_tier,
            },
            "tests": {
                "total": total_tests,
                "completed": completed_tests,
                "pass_rate": round(completed_tests / total_tests * 100, 2)
                if total_tests > 0
                else 0,
            },
            "exams": {
                "registrations": exam_registrations,
            },
            "subscriptions": {
                "active": active_subs,
                "total_spent": float(total_spent),
            },
            "recent_activity": [
                {
                    "type": "test",
                    "test_id": str(attempt.id),
                    "status": attempt.status,
                    "score": attempt.score,
                    "created_at": attempt.created_at,
                }
                for attempt in recent_activity
            ],
        }

    # =====================
    # ADMIN SUMMARY DASHBOARD
    # =====================

    async def get_admin_summary(self) -> Dict[str, Any]:
        """Get comprehensive admin dashboard summary"""

        # User stats
        total_users = (
            await self.db.execute(select(func.count()).select_from(User))
        ).scalar_one()

        active_users = (
            await self.db.execute(
                select(func.count()).select_from(User).where(User.status == "active")
            )
        ).scalar_one()

        # Subscription stats
        active_subs = (
            await self.db.execute(
                select(func.count())
                .select_from(Subscription)
                .where(Subscription.status.in_(["active", "trial"]))
            )
        ).scalar_one()

        expired_subs = (
            await self.db.execute(
                select(func.count())
                .select_from(Subscription)
                .where(Subscription.status == "expired")
            )
        ).scalar_one()

        # Revenue
        total_revenue = (
            await self.db.execute(
                select(func.sum(Payment.amount))
                .select_from(Payment)
                .where(Payment.status == "completed")
            )
        ).scalar_one() or 0.0

        monthly_revenue = (
            await self.db.execute(
                select(func.sum(Payment.amount))
                .select_from(Payment)
                .where(
                    and_(
                        Payment.status == "completed",
                        Payment.created_at
                        >= datetime.now(timezone.utc) - timedelta(days=30),
                    )
                )
            )
        ).scalar_one() or 0.0

        # Test stats
        total_tests = (
            await self.db.execute(select(func.count()).select_from(ReadingAttempt))
        ).scalar_one()

        completed_tests = (
            await self.db.execute(
                select(func.count())
                .select_from(ReadingAttempt)
                .where(ReadingAttempt.is_completed == True)
            )
        ).scalar_one()

        # Exam stats
        total_exams = (
            await self.db.execute(select(func.count()).select_from(Exam))
        ).scalar_one()

        total_registrations = (
            await self.db.execute(select(func.count()).select_from(ExamRegistration))
        ).scalar_one()

        # Promo codes
        active_promos = (
            await self.db.execute(
                select(func.count())
                .select_from(PromoCode)
                .where(PromoCode.is_active == True)
            )
        ).scalar_one()

        # Notifications
        total_notifs = (
            await self.db.execute(select(func.count()).select_from(Notification))
        ).scalar_one()

        unread_notifs = (
            await self.db.execute(
                select(func.count())
                .select_from(Notification)
                .where(Notification.is_read == False)
            )
        ).scalar_one()

        return {
            "users": {
                "total": total_users,
                "active": active_users,
                "inactive": total_users - active_users,
            },
            "subscriptions": {
                "active": active_subs,
                "expired": expired_subs,
                "revenue_total": float(total_revenue),
                "revenue_monthly": float(monthly_revenue),
            },
            "tests": {
                "total": total_tests,
                "completed": completed_tests,
                "completion_rate": round(completed_tests / total_tests * 100, 2)
                if total_tests > 0
                else 0,
            },
            "exams": {
                "total": total_exams,
                "registrations": total_registrations,
            },
            "promo_codes": {
                "active": active_promos,
            },
            "notifications": {
                "total": total_notifs,
                "unread": unread_notifs,
            },
        }

    # =====================
    # CONTENT MANAGEMENT - IELTS READING
    # =====================

    async def get_all_tests(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get all IELTS reading tests (admin)"""
        stmt = select(ReadingTest)

        if status:
            stmt = stmt.where(ReadingTest.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(ReadingTest.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        tests = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "slug": t.slug,
                    "status": t.status,
                    "difficulty": t.difficulty,
                    "created_at": t.created_at,
                }
                for t in tests
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    async def get_all_exams_admin(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get all exams (admin)"""
        stmt = select(Exam)
        if status:
            stmt = stmt.where(Exam.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(Exam.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        exams = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(e.id),
                    "title": e.title,
                    "exam_date": e.exam_date,
                    "status": e.status,
                    "location": e.location,
                    "registrations_count": len(e.registrations)
                    if e.registrations
                    else 0,
                }
                for e in exams
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    async def get_exam_registrations(
        self,
        exam_id: uuid.UUID,
        page: int = 1,
        size: int = 20,
    ) -> Dict[str, Any]:
        """Get registrations for a specific exam"""
        from app.modules.exam.models import ExamRegistration

        stmt = select(ExamRegistration).where(ExamRegistration.exam_id == exam_id)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(ExamRegistration.registered_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        registrations = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(r.id),
                    "full_name": r.full_name,
                    "unique_id": r.unique_id,
                    "email": r.email,
                    "gender": r.gender,
                    "status": r.status,
                    "registered_at": r.registered_at,
                }
                for r in registrations
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    # =====================
    # PAYMENT MANAGEMENT
    # =====================

    async def get_all_payments_admin(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get all payments (admin)"""
        stmt = select(Payment).options(selectinload(Payment.user))

        if status:
            stmt = stmt.where(Payment.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(Payment.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        payments = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(p.id),
                    "user_email": p.user.email if p.user else None,
                    "amount": float(p.amount),
                    "currency": p.currency,
                    "status": p.status,
                    "provider": p.provider,
                    "created_at": p.created_at,
                }
                for p in payments
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    async def update_payment_status(
        self,
        payment_id: uuid.UUID,
        new_status: str,
    ) -> bool:
        """Update payment status"""
        result = await self.db.execute(select(Payment).where(Payment.id == payment_id))
        payment = result.scalar_one_or_none()

        if not payment:
            return False

        payment.status = new_status
        payment.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        return True

    # =====================
    # ROLE MANAGEMENT
    # =====================

    async def get_all_roles(self) -> List[Dict]:
        """Get all roles"""
        result = await self.db.execute(select(Role).order_by(Role.name))
        roles = list(result.scalars().all())

        return [
            {
                "id": r.id,
                "name": r.name,
                "description": r.description,
                "users_count": len(r.users) if r.users else 0,
            }
            for r in roles
        ]

    async def create_role(
        self,
        name: str,
        description: Optional[str] = None,
    ) -> Dict:
        """Create a new role"""
        # Check if role exists
        result = await self.db.execute(select(Role).where(Role.name == name.upper()))
        if result.scalar_one_or_none():
            return {"success": False, "error": "Role already exists"}

        role = Role(name=name.upper(), description=description)
        self.db.add(role)
        await self.db.commit()
        await self.db.refresh(role)

        return {
            "success": True,
            "role": {
                "id": role.id,
                "name": role.name,
                "description": role.description,
            },
        }

    async def delete_role(self, role_id: int) -> bool:
        """Delete a role"""
        result = await self.db.execute(select(Role).where(Role.id == role_id))
        role = result.scalar_one_or_none()
        if not role:
            return False
        await self.db.delete(role)
        await self.db.commit()
        return True

    # =====================
    # LOCATION MANAGEMENT (ADMIN)
    # =====================

    # Regions
    async def list_regions(self, skip: int = 0, limit: int = 100) -> List[Dict]:
        stmt = select(Region).order_by(Region.id).offset(skip).limit(limit)
        regions = (await self.db.execute(stmt)).scalars().all()
        return [{"id": r.id, "name": r.name} for r in regions]

    async def get_region(self, region_id: int) -> Optional[Dict]:
        result = await self.db.execute(select(Region).where(Region.id == region_id))
        region = result.scalar_one_or_none()
        if not region:
            return None
        return {"id": region.id, "name": region.name}

    async def create_region(self, payload: RegionCreateSchema) -> Dict:
        region = Region(name=payload.name)
        self.db.add(region)
        await self.db.commit()
        await self.db.refresh(region)
        return {"id": region.id, "name": region.name}

    async def update_region(
        self, region_id: int, payload: RegionCreateSchema
    ) -> Optional[Dict]:
        result = await self.db.execute(select(Region).where(Region.id == region_id))
        region = result.scalar_one_or_none()
        if not region:
            return None
        region.name = payload.name
        await self.db.commit()
        await self.db.refresh(region)
        return {"id": region.id, "name": region.name}

    async def delete_region(self, region_id: int) -> bool:
        result = await self.db.execute(select(Region).where(Region.id == region_id))
        region = result.scalar_one_or_none()
        if not region:
            return False
        await self.db.delete(region)
        await self.db.commit()
        return True

    # Districts
    async def list_districts(
        self, skip: int = 0, limit: int = 100, region_id: Optional[int] = None
    ) -> List[Dict]:
        stmt = select(District).order_by(District.id)
        if region_id:
            stmt = stmt.where(District.region_id == region_id)
        stmt = stmt.offset(skip).limit(limit)
        districts = (await self.db.execute(stmt)).scalars().all()
        return [
            {"id": d.id, "name": d.name, "region_id": d.region_id} for d in districts
        ]

    async def get_district(self, district_id: int) -> Optional[Dict]:
        result = await self.db.execute(
            select(District).where(District.id == district_id)
        )
        district = result.scalar_one_or_none()
        if not district:
            return None
        return {
            "id": district.id,
            "name": district.name,
            "region_id": district.region_id,
        }

    async def create_district(self, payload: DistrictCreateSchema) -> Dict:
        district = District(name=payload.name, region_id=payload.region_id)
        self.db.add(district)
        await self.db.commit()
        await self.db.refresh(district)
        return {
            "id": district.id,
            "name": district.name,
            "region_id": district.region_id,
        }

    async def update_district(
        self, district_id: int, payload: DistrictCreateSchema
    ) -> Optional[Dict]:
        result = await self.db.execute(
            select(District).where(District.id == district_id)
        )
        district = result.scalar_one_or_none()
        if not district:
            return None
        district.name = payload.name
        district.region_id = payload.region_id
        await self.db.commit()
        await self.db.refresh(district)
        return {
            "id": district.id,
            "name": district.name,
            "region_id": district.region_id,
        }

    async def delete_district(self, district_id: int) -> bool:
        result = await self.db.execute(
            select(District).where(District.id == district_id)
        )
        district = result.scalar_one_or_none()
        if not district:
            return False
        await self.db.delete(district)
        await self.db.commit()
        return True

    # Villages
    async def list_villages(
        self, skip: int = 0, limit: int = 100, district_id: Optional[int] = None
    ) -> List[Dict]:
        stmt = select(Village).order_by(Village.id)
        if district_id:
            stmt = stmt.where(Village.district_id == district_id)
        stmt = stmt.offset(skip).limit(limit)
        villages = (await self.db.execute(stmt)).scalars().all()
        return [
            {"id": v.id, "name": v.name, "district_id": v.district_id} for v in villages
        ]

    async def get_village(self, village_id: int) -> Optional[Dict]:
        result = await self.db.execute(select(Village).where(Village.id == village_id))
        village = result.scalar_one_or_none()
        if not village:
            return None
        return {
            "id": village.id,
            "name": village.name,
            "district_id": village.district_id,
        }

    async def create_village(self, payload: VillageCreateSchema) -> Dict:
        village = Village(name=payload.name, district_id=payload.district_id)
        self.db.add(village)
        await self.db.commit()
        await self.db.refresh(village)
        return {
            "id": village.id,
            "name": village.name,
            "district_id": village.district_id,
        }

    async def update_village(
        self, village_id: int, payload: VillageCreateSchema
    ) -> Optional[Dict]:
        result = await self.db.execute(select(Village).where(Village.id == village_id))
        village = result.scalar_one_or_none()
        if not village:
            return None
        village.name = payload.name
        village.district_id = payload.district_id
        await self.db.commit()
        await self.db.refresh(village)
        return {
            "id": village.id,
            "name": village.name,
            "district_id": village.district_id,
        }

    async def delete_village(self, village_id: int) -> bool:
        result = await self.db.execute(select(Village).where(Village.id == village_id))
        village = result.scalar_one_or_none()
        if not village:
            return False
        await self.db.delete(village)
        await self.db.commit()
        return True

    # =====================
    # SUBSCRIPTION MANAGEMENT
    # =====================

    async def get_all_subscriptions(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get all subscriptions (admin)"""
        stmt = select(Subscription).options(
            selectinload(Subscription.user),
            selectinload(Subscription.plan),
        )

        if status:
            stmt = stmt.where(Subscription.status == status)

        total = (
            await self.db.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        stmt = stmt.order_by(Subscription.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        subscriptions = (await self.db.execute(stmt)).scalars().all()

        return {
            "items": [
                {
                    "id": str(s.id),
                    "user_email": s.user.email if s.user else None,
                    "plan_name": s.plan.name if s.plan else None,
                    "status": s.status,
                    "starts_at": s.start_date,
                    "expires_at": s.end_date,
                    "auto_renew": s.auto_renew,
                    "created_at": s.created_at,
                }
                for s in subscriptions
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size if total else 0,
        }

    async def update_subscription_status(
        self,
        subscription_id: uuid.UUID,
        new_status: str,
    ) -> bool:
        """Update subscription status"""
        result = await self.db.execute(
            select(Subscription).where(Subscription.id == subscription_id)
        )
        subscription = result.scalar_one_or_none()

        if not subscription:
            return False

        subscription.status = new_status
        subscription.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        return True

    async def extend_subscription(
        self,
        subscription_id: uuid.UUID,
        days: int,
    ) -> bool:
        """Extend subscription expiry date"""
        result = await self.db.execute(
            select(Subscription).where(Subscription.id == subscription_id)
        )
        subscription = result.scalar_one_or_none()

        if not subscription:
            return False

        from datetime import timedelta

        if subscription.end_date:
            subscription.end_date = subscription.end_date + timedelta(days=days)
        else:
            subscription.end_date = datetime.now(timezone.utc) + timedelta(days=days)

        subscription.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        return True
