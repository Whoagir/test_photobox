import aiohttp
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from typing import Optional
from src.services.providers.base import BaseNotificationProvider, NotificationResult

class EmailProvider(BaseNotificationProvider):
    def _validate_config(self) -> None:
        required_fields = ['api_key', 'from_email']
        for field in required_fields:
            if field not in self.config:
                raise ValueError(f"Missing required config: {field}")
    
    async def send(
        self, 
        recipient: str, 
        message: str, 
        subject: Optional[str] = None
    ) -> NotificationResult:
        try:
            sg = SendGridAPIClient(self.config['api_key'])
            mail = Mail(
                from_email=self.config['from_email'],
                to_emails=recipient,
                subject=subject or "Notification",
                html_content=message
            )
            
            response = await self._send_async(sg, mail)
            
            return NotificationResult(
                success=True,
                channel="email",
                message_id=response.headers.get('X-Message-Id'),
                metadata={'status_code': response.status_code}
            )
        except Exception as e:
            self.logger.error(f"Email send failed: {str(e)}")
            return NotificationResult(
                success=False,
                channel="email",
                error=str(e)
            )
    
    async def _send_async(self, client, mail):
        # Асинхронная обертка для SendGrid
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, client.send, mail)
    
    async def check_availability(self) -> bool:
        try:
            # Проверка доступности API
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    'https://api.sendgrid.com/v3/scopes',
                    headers={'Authorization': f'Bearer {self.config["api_key"]}'}
                ) as response:
                    return response.status == 200
        except:
            return False
