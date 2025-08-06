from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

@dataclass
class NotificationResult:
    success: bool
    channel: str
    message_id: Optional[str] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class BaseNotificationProvider(ABC):
    """Базовый класс для всех провайдеров уведомлений"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self._validate_config()
    
    @abstractmethod
    def _validate_config(self) -> None:
        """Валидация конфигурации провайдера"""
        pass
    
    @abstractmethod
    async def send(
        self, 
        recipient: str, 
        message: str, 
        **kwargs
    ) -> NotificationResult:
        """Отправка уведомления"""
        pass
    
    @abstractmethod
    async def check_availability(self) -> bool:
        """Проверка доступности провайдера"""
        pass
