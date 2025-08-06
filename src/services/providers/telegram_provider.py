from telegram import Bot
from telegram.error import TelegramError
from typing import Dict, Any
from src.services.providers.base import BaseNotificationProvider, NotificationResult

class TelegramProvider(BaseNotificationProvider):
    """Провайдер для отправки уведомлений в Telegram."""
    
    def _validate_config(self) -> None:
        if 'bot_token' not in self.config:
            raise ValueError("Missing required config: bot_token")
            
    async def send(
        self, 
        recipient: str,  # recipient is chat_id
        message: str, 
        **kwargs
    ) -> NotificationResult:
        try:
            bot = Bot(token=self.config['bot_token'])
            async with bot:
                msg = await bot.send_message(chat_id=recipient, text=message)
                return NotificationResult(
                    success=True,
                    channel="telegram",
                    message_id=str(msg.message_id)
                )
        except TelegramError as e:
            self.logger.error(f"Telegram send failed: {str(e)}")
            return NotificationResult(
                success=False,
                channel="telegram",
                error=str(e)
            )
        except Exception as e:
            self.logger.error(f"An unexpected error occurred in TelegramProvider: {str(e)}")
            return NotificationResult(
                success=False,
                channel="telegram",
                error="An unexpected error occurred"
            )

    async def check_availability(self) -> bool:
        try:
            bot = Bot(token=self.config['bot_token'])
            async with bot:
                await bot.get_me()
            return True
        except Exception:
            return False
