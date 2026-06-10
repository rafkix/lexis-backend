import httpx
from typing import Optional


class TelegramService:
    """Service for sending Telegram notifications via Bot API"""

    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    async def send_message(
        self,
        chat_id: str,
        text: str,
        parse_mode: str = "HTML",
        disable_web_page_preview: bool = True,
    ) -> dict:
        """Send a message via Telegram Bot API (async)."""
        url = f"{self.api_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": disable_web_page_preview,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(url, json=payload)
            result = response.json()

            if not result.get("ok"):
                print(f"Telegram API error: {result.get('description')}")
                return {"success": False, "error": result.get("description")}

            return {"success": True, "message_id": result["result"]["message_id"]}
        except Exception as e:
            print(f"Failed to send Telegram message: {e}")
            return {"success": False, "error": str(e)}

    async def send_notification(
        self,
        chat_id: str,
        title: str,
        message: str,
        notification_type: str = "INFO",
    ) -> dict:
        """Send a formatted notification message."""
        emoji_map = {
            "INFO": "ℹ️", "SUCCESS": "✅", "WARNING": "⚠️", "ERROR": "❌",
            "PAYMENT": "💳", "SUBSCRIPTION": "📦", "SECURITY": "🔒",
            "SYSTEM": "⚙️", "VIDEO": "📹", "ADS": "📢",
        }
        emoji = emoji_map.get(notification_type, "📢")
        text = f"{emoji} <b>{title}</b>\n\n{message}"
        return await self.send_message(chat_id, text)


def get_telegram_service() -> Optional[TelegramService]:
    """Factory function to create TelegramService from settings."""
    from app.core.config import settings

    if not settings.TELEGRAM_BOT_TOKEN:
        return None

    return TelegramService(settings.TELEGRAM_BOT_TOKEN)
