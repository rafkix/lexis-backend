# app/modules/notifications/schemas.py
import uuid
from datetime import datetime
from typing import Optional, Any
<<<<<<< HEAD
from pydantic import BaseModel, Field
=======
from pydantic import BaseModel
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

from app.modules.notifications.models import NotificationType


class NotificationOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    type: NotificationType
    title: str
    message: str
    data: Optional[dict]
    is_read: bool
    read_at: Optional[datetime]
    expires_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationCreate(BaseModel):
<<<<<<< HEAD
    """Used internally by the service to create a notification."""
=======
    """Service ichida notification yaratish uchun."""
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    user_id: uuid.UUID
    type: NotificationType = NotificationType.INFO
    title: str
    message: str
    data: Optional[dict] = None
    expires_at: Optional[datetime] = None


<<<<<<< HEAD
class BroadcastNotificationCreate(BaseModel):
    type: NotificationType = NotificationType.INFO
    title: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1)
    data: Optional[dict] = None
    expires_at: Optional[datetime] = None


class NotificationUpdate(BaseModel):
    type: Optional[NotificationType] = None
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    message: Optional[str] = Field(None, min_length=1)
    data: Optional[dict] = None
    expires_at: Optional[datetime] = None


=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
class NotificationSettingOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    email_enabled: bool
    telegram_enabled: bool
    sms_enabled: bool
    push_enabled: bool
    payment_notifications: bool
    subscription_notifications: bool
    security_notifications: bool
    marketing_notifications: bool
    updated_at: datetime

    model_config = {"from_attributes": True}


class NotificationSettingUpdate(BaseModel):
    email_enabled: Optional[bool] = None
    telegram_enabled: Optional[bool] = None
    sms_enabled: Optional[bool] = None
    push_enabled: Optional[bool] = None
    payment_notifications: Optional[bool] = None
    subscription_notifications: Optional[bool] = None
    security_notifications: Optional[bool] = None
    marketing_notifications: Optional[bool] = None


class PaginatedNotifications(BaseModel):
    items: list[NotificationOut]
    total: int
    page: int
    size: int
    pages: int
    unread_count: int


class UnreadCount(BaseModel):
    count: int


class AdminNotificationStats(BaseModel):
    total: int
    unread: int
    by_type: dict[str, int]
    last_24h: int


class BroadcastResponse(BaseModel):
    sent: int
    message: str


class DeleteCountResponse(BaseModel):
    deleted: int
    message: str


class MarkAllResponse(BaseModel):
    marked: int
    message: str
