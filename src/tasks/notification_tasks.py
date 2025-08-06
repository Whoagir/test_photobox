from celery import Celery, Task
from celery.utils.log import get_task_logger
import asyncio
from typing import List, Dict

app = Celery('notifications')
logger = get_task_logger(__name__)

class NotificationTask(Task):
    """Базовый класс для задач уведомлений"""
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3, 'countdown': 5}
    
    def __init__(self):
        super().__init__()
        self._notification_manager = None
    
    @property
    def notification_manager(self):
        if self._notification_manager is None:
            # Ленивая инициализация
            from src.services.notification_manager import NotificationManager
            from src.core.config import get_providers
            self._notification_manager = NotificationManager(get_providers())
        return self._notification_manager

@app.task(base=NotificationTask, bind=True)
def send_notification_task(
    self,
    user_id: str,
    message: str,
    channels: List[str],
    user_contacts: Dict[str, str]
):
    """Асинхронная задача отправки уведомления"""
    try:
        # Запуск асинхронного кода в синхронном контексте
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(
            self.notification_manager.send_notification(
                user_id=user_id,
                message=message,
                channels=channels,
                user_contacts=user_contacts
            )
        )
        
        logger.info(f"Notification sent: {result['notification_id']}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to send notification: {str(e)}")
        raise self.retry(exc=e)
