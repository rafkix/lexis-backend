# app/modules/notifications/service.py
<<<<<<< HEAD
import asyncio
import html
import logging
import uuid
import math
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, func, update
=======
import uuid
import math
from datetime import datetime
from typing import Optional

from sqlalchemy import select, func, and_, update
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models import (
    Notification, NotificationSetting, NotificationType
)
from app.modules.notifications.schemas import (
<<<<<<< HEAD
    NotificationCreate, NotificationSettingUpdate,
)
from app.core.email import send_email

logger = logging.getLogger(__name__)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


async def _send_email_with_retry(
    to: str,
    subject: str,
    body: str,
    max_retries: int = 3,
    delay: float = 2.0,
) -> bool:
    """Send email with exponential backoff retry."""
    for attempt in range(max_retries):
        try:
            await send_email(to=to, subject=subject, body=body)
            return True
        except Exception as exc:
            if attempt < max_retries - 1:
                wait = delay * (2 ** attempt)
                logger.warning(
                    "Email to %s failed (attempt %d/%d): %s — retrying in %.1fs",
                    to, attempt + 1, max_retries, exc, wait,
                )
                await asyncio.sleep(wait)
            else:
                logger.error("Email to %s failed after %d attempts: %s", to, max_retries, exc)
    return False


def _build_notification_email(title: str, message: str, data: Optional[dict]) -> str:
    action_link = ""
    if data and "url" in data:
        action_link = f'<p style="margin-top:1rem;"><a href="{data["url"]}" style="color:#4f46e5;">Open →</a></p>'
    safe_title = html.escape(title)
    safe_message = html.escape(message)
    return (
        '<div style="max-width:600px;margin:0 auto;font-family:sans-serif;'
        'border:1px solid #eee;border-radius:8px;overflow:hidden;">'
        '<div style="background:#4f46e5;padding:1.5rem 2rem;">'
        '<h1 style="color:#fff;margin:0;font-size:20px;">Lexis</h1>'
        "</div>"
        '<div style="padding:2rem;">'
        f'<h2 style="font-size:18px;margin:0 0 1rem;">{safe_title}</h2>'
        f'<p style="color:#555;line-height:1.6;margin:0;">{safe_message}</p>'
        f"{action_link}"
        "</div>"
        '<div style="background:#f9f9f9;padding:1rem 2rem;text-align:center;border-top:1px solid #eee;">'
        '<p style="font-size:12px;color:#bbb;margin:0;">&copy; 2026 Lexis. All rights reserved.</p>'
        "</div>"
        "</div>"
    )
=======
    NotificationCreate, NotificationSettingUpdate
)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _now(self) -> datetime:
<<<<<<< HEAD
        return _utcnow()

    def _payload(self, data) -> dict:
        if hasattr(data, "model_dump"):
            return data.model_dump(exclude_unset=True)
        return dict(data or {})

    def _track_email_task(self, task: asyncio.Task) -> None:
        def _log_failure(done: asyncio.Task) -> None:
            try:
                done.result()
            except Exception as exc:
                logger.error("Background notification email task failed: %s", exc)

        task.add_done_callback(_log_failure)

    # ─── HELPERS ──────────────────────────────────────────────
    
=======
        return datetime.utcnow()

    # ════════════════════════════════════════════════════════════════
    # HELPERS — boshqa service lardan chaqirish uchun
    # ════════════════════════════════════════════════════════════════

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def send(
        self,
        user_id    : uuid.UUID,
        title      : str,
        message    : str,
        type       : NotificationType = NotificationType.INFO,
        data       : Optional[dict]   = None,
        expires_at : Optional[datetime] = None,
    ) -> Notification:
<<<<<<< HEAD
        """Send notification to a user (in-app + email if enabled)."""
        # Create in-app notification
=======
        """Istalgan joydan tez notification yuborish."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        notification = Notification(
            user_id    = user_id,
            type       = type,
            title      = title,
            message    = message,
            data       = data,
            expires_at = expires_at,
        )
        self.db.add(notification)
<<<<<<< HEAD
        
        # Get user email and settings
        from app.modules.auth.models import User
        user_result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = user_result.scalar_one_or_none()
        
        if user and user.email:
            # Check notification settings
            settings_result = await self.db.execute(
                select(NotificationSetting).where(
                    NotificationSetting.user_id == user_id
                )
            )
            settings = settings_result.scalar_one_or_none()
            
            # Send email if enabled (default is True)
            send_email_enabled = True
            if settings and hasattr(settings, 'email_enabled'):
                send_email_enabled = settings.email_enabled
            
            if send_email_enabled:
                html_body = _build_notification_email(title, message, data)
                self._track_email_task(asyncio.create_task(
                    _send_email_with_retry(
                        to=user.email,
                        subject=title,
                        body=html_body,
                    )
                ))
        
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

<<<<<<< HEAD
    async def broadcast(
        self,
        data: dict,
        user_ids: Optional[list[uuid.UUID]] = None,
    ) -> int:
        """Send broadcast notification. If user_ids is None, send to all users."""
        payload = self._payload(data)
        title = payload.get("title", "Notification")
        message = payload.get("message", "")
        notif_type = payload.get("type", NotificationType.INFO)
        if not isinstance(notif_type, NotificationType):
            notif_type = NotificationType(notif_type)
        expires_at = payload.get("expires_at")
        
        if user_ids:
            count = 0
            for user_id in user_ids:
                await self.send(
                    user_id=user_id,
                    title=title,
                    message=message,
                    type=notif_type,
                    data=payload.get("data"),
                    expires_at=expires_at,
                )
                count += 1
            return count
        else:
            from app.modules.auth.models import User
            result = await self.db.execute(select(User.id))
            user_ids_all = [row[0] for row in result.all()]
            
            count = 0
            for user_id in user_ids_all:
                await self.send(
                    user_id=user_id,
                    title=title,
                    message=message,
                    type=notif_type,
                    data=payload.get("data"),
                    expires_at=expires_at,
                )
                count += 1
            return count

    async def get_stats(self) -> dict:
        """Get notification statistics (admin)."""
        from datetime import timedelta
        total = (await self.db.execute(
            select(func.count()).select_from(Notification)
        )).scalar_one()

        unread = (await self.db.execute(
            select(func.count()).select_from(Notification).where(
                Notification.is_read == False
            )
        )).scalar_one()

        by_type = {}
        for notif_type in NotificationType:
            count = (await self.db.execute(
                select(func.count()).select_from(Notification).where(
                    Notification.type == notif_type
                )
            )).scalar_one()
            by_type[notif_type.value] = count

        last_24h = (await self.db.execute(
            select(func.count()).select_from(Notification).where(
                Notification.created_at >= self._now() - timedelta(hours=24)
            )
        )).scalar_one()

        return {
            "total": total,
            "unread": unread,
            "by_type": by_type,
            "last_24h": last_24h,
        }

    # ─── LIST / GET ──────────────────────────────────────────────
    
=======
    # ════════════════════════════════════════════════════════════════
    # LIST / GET
    # ════════════════════════════════════════════════════════════════

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def get_notifications(
        self,
        user_id  : uuid.UUID,
        page     : int = 1,
        size     : int = 20,
        unread_only: bool = False,
        type     : Optional[NotificationType] = None,
    ) -> dict:
        stmt = select(Notification).where(Notification.user_id == user_id)

        if unread_only:
            stmt = stmt.where(Notification.is_read == False)
        if type:
            stmt = stmt.where(Notification.type == type)

<<<<<<< HEAD
        # Not expired notifications
=======
        # O'tmagan (expired emas) notificationlar
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        stmt = stmt.where(
            (Notification.expires_at == None) |
            (Notification.expires_at > self._now())
        )

<<<<<<< HEAD
        # Total count
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()

        # Unread count
=======
        # Umumiy son
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()

        # O'qilmagan sonini alohida olish
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        unread_stmt = select(func.count()).where(
            Notification.user_id == user_id,
            Notification.is_read == False,
        )
        unread_count = (await self.db.execute(unread_stmt)).scalar_one()

        stmt = stmt.order_by(Notification.created_at.desc())
        stmt = stmt.offset((page - 1) * size).limit(size)
        items = (await self.db.execute(stmt)).scalars().all()

        return {
            "items"       : items,
            "total"       : total,
            "page"        : page,
            "size"        : size,
            "pages"       : math.ceil(total / size) if total else 0,
            "unread_count": unread_count,
        }

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        return result.scalar_one()

<<<<<<< HEAD
    # ─── MARK AS READ ──────────────────────────────────────────────
    
=======
    # ════════════════════════════════════════════════════════════════
    # MARK AS READ
    # ════════════════════════════════════════════════════════════════

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def mark_as_read(
        self,
        notification_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Notification:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id,
            )
        )
        notification = result.scalar_one_or_none()
        if not notification:
<<<<<<< HEAD
            raise ValueError("Notification not found")
=======
            raise ValueError("Notification topilmadi")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        if not notification.is_read:
            notification.is_read = True
            notification.read_at = self._now()
            await self.db.commit()
            await self.db.refresh(notification)

        return notification

    async def mark_all_as_read(self, user_id: uuid.UUID) -> int:
<<<<<<< HEAD
        """Mark all unread notifications as read."""
=======
        """Barcha o'qilmagan notificationlarni o'qildi deb belgilash."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        now = self._now()
        result = await self.db.execute(
            update(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
            .values(is_read=True, read_at=now)
        )
        await self.db.commit()
        return result.rowcount

<<<<<<< HEAD
    async def admin_update(
        self,
        notification_id: uuid.UUID,
        data: "NotificationCreate",
    ) -> Notification:
        """Update notification (admin)."""
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        notification = result.scalar_one_or_none()
        if not notification:
            raise ValueError("Notification not found")

        update_data = self._payload(data)
        update_data.pop("user_id", None)
        for field, value in update_data.items():
            if hasattr(notification, field) and field not in ["id", "created_at", "user_id"]:
                setattr(notification, field, value)

        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    # ─── DELETE ──────────────────────────────────────────────
    
=======
    # ════════════════════════════════════════════════════════════════
    # DELETE
    # ════════════════════════════════════════════════════════════════

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def delete_notification(
        self,
        notification_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id,
            )
        )
        notification = result.scalar_one_or_none()
        if not notification:
<<<<<<< HEAD
            raise ValueError("Notification not found")
=======
            raise ValueError("Notification topilmadi")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        await self.db.delete(notification)
        await self.db.commit()

    async def delete_all_read(self, user_id: uuid.UUID) -> int:
<<<<<<< HEAD
        """Delete all read notifications."""
=======
        """O'qilgan barcha notificationlarni o'chirish."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        result = await self.db.execute(
            select(Notification).where(
                Notification.user_id == user_id,
                Notification.is_read == True,
            )
        )
        notifications = result.scalars().all()
        count = len(notifications)

        for n in notifications:
            await self.db.delete(n)

        await self.db.commit()
        return count

<<<<<<< HEAD
    async def delete_all_for_user(self, user_id: uuid.UUID) -> int:
        """Delete all notifications for a user (admin)."""
        result = await self.db.execute(
            select(Notification).where(Notification.user_id == user_id)
        )
        notifications = result.scalars().all()
        count = len(notifications)

        for n in notifications:
            await self.db.delete(n)

        await self.db.commit()
        return count

    # ─── SETTINGS ──────────────────────────────────────────────
    
=======
    # ════════════════════════════════════════════════════════════════
    # SETTINGS
    # ════════════════════════════════════════════════════════════════

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    async def get_or_create_settings(
        self, user_id: uuid.UUID
    ) -> NotificationSetting:
        result = await self.db.execute(
            select(NotificationSetting).where(
                NotificationSetting.user_id == user_id
            )
        )
        settings = result.scalar_one_or_none()

        if not settings:
            settings = NotificationSetting(user_id=user_id)
            self.db.add(settings)
            await self.db.commit()
            await self.db.refresh(settings)

        return settings

    async def update_settings(
        self,
        user_id: uuid.UUID,
        data: NotificationSettingUpdate,
    ) -> NotificationSetting:
        settings = await self.get_or_create_settings(user_id)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(settings, field, value)
        settings.updated_at = self._now()

        await self.db.commit()
        await self.db.refresh(settings)
        return settings
