import uuid
from src.services.providers.base import BaseNotificationProvider, NotificationResult

class SmsProvider(BaseNotificationProvider):
    """
    Мок-провайдер для SMS.
    Имитирует успешную отправку без реального взаимодействия с API.
    """
    
    def _validate_config(self) -> None:
        # No config needed for a mock provider
        pass
            
    async def send(
        self, 
        recipient: str,
        message: str, 
        **kwargs
    ) -> NotificationResult:
        self.logger.info(f"Mock sending SMS to {recipient}: '{message}'")
        # Имитируем успешный результат
        return NotificationResult(
            success=True,
            channel="sms",
            message_id=f"mock-sms-{uuid.uuid4()}"
        )

    async def check_availability(self) -> bool:
        # Мок-провайдер всегда доступен
        return True
