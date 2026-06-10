from typing import Optional, Dict, List


class AdService:
    """Service for sending ads and video notifications via multiple channels"""
    
    def __init__(self, db=None):
        self.db = db
    
    async def send_video_notification(
        self,
        user_id: str,
        video_title: str,
        video_url: str,
        description: Optional[str] = None,
    ) -> dict:
        """Send notification about new video content"""
        from app.modules.notifications.service import NotificationService
        from app.modules.notifications.models import NotificationType
        
        if not self.db:
            return {"success": False, "error": "No database connection"}
        
        notification_service = NotificationService(self.db)
        
        title = f"New Video: {video_title}"
        message = f"Check out our new video: {video_url}"
        if description:
            message += f"\n\n{description}"
        
        try:
            notification = await notification_service.send(
                user_id=user_id,
                title=title,
                message=message,
                type=NotificationType.VIDEO,
                data={"video_url": video_url, "title": video_title}
            )
            return {"success": True, "notification_id": str(notification.id)}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_ad_notification(
        self,
        user_id: str,
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
        image_url: Optional[str] = None,
    ) -> dict:
        """Send advertisement notification"""
        from app.modules.notifications.service import NotificationService
        from app.modules.notifications.models import NotificationType
        
        if not self.db:
            return {"success": False, "error": "No database connection"}
        
        notification_service = NotificationService(self.db)
        
        title = f"📢 {ad_title}"
        message = ad_content
        data = {"ad_title": ad_title}
        if ad_url:
            data["ad_url"] = ad_url
        if image_url:
            data["image_url"] = image_url
        
        try:
            notification = await notification_service.send(
                user_id=user_id,
                title=title,
                message=message,
                type=NotificationType.ADS,
                data=data
            )
            return {"success": True, "notification_id": str(notification.id)}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_bulk_ads(
        self,
        user_ids: list,
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
    ) -> dict:
        """Send ad to multiple users"""
        success_count = 0
        failed_count = 0
        
        for user_id in user_ids:
            result = await self.send_ad_notification(
                user_id=user_id,
                ad_title=ad_title,
                ad_content=ad_content,
                ad_url=ad_url,
            )
            if result["success"]:
                success_count += 1
            else:
                failed_count += 1
        
        return {
            "success": True,
            "sent": success_count,
            "failed": failed_count,
        }
    
    async def send_email_ad(
        self,
        to_email: str,
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
    ) -> dict:
        """Send advertisement via email"""
        from app.modules.email_templates.templates import ad_email_html
        
        subject = f"📢 Special Offer: {ad_title}"
        
        html_body = ad_email_html(ad_title, ad_content, ad_url)
        
        try:
            await send_email(to_email, subject, html_body)
            return {"success": True, "message": "Email ad sent"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_telegram_ad(
        self,
        chat_id: str,
        ad_title: str,
        ad_content: str,
        ad_url: Optional[str] = None,
    ) -> dict:
        """Send advertisement via Telegram"""
        from app.modules.notifications.telegram_service import TelegramService
        from app.core.config import settings
        
        if not settings.TELEGRAM_BOT_TOKEN:
            return {"success": False, "error": "Telegram bot token not configured"}
        
        telegram_service = TelegramService(settings.TELEGRAM_BOT_TOKEN)
        
        text = f"📢 <b>{ad_title}</b>\n\n{ad_content}"
        if ad_url:
            text += f"\n\n<a href='{ad_url}'>Learn More</a>"
        
        return await telegram_service.send_message(chat_id, text, parse_mode="HTML")


def get_ad_service(db=None) -> AdService:
    """Factory function to create AdService"""
    return AdService(db)
