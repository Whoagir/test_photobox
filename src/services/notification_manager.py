from typing import List, Dict, Any, Optional
from collections import defaultdict
import asyncio
import uuid
from datetime import datetime
from src.services.providers.base import BaseNotificationProvider

class NotificationManager:
    """Оркестратор для управления отправкой уведомлений"""
    
    def __init__(self, providers: Dict[str, BaseNotificationProvider]):
        self.providers = providers
        self.fallback_chain = self._build_fallback_chain()
        
    def _build_fallback_chain(self) -> Dict[str, List[str]]:
        """Построение цепочки fallback для каждого канала"""
        return {
            'email': ['email', 'telegram', 'sms'],
            'sms': ['sms', 'telegram', 'email'],
            'telegram': ['telegram', 'email', 'sms']
        }
    
    async def send_notification(
        self,
        user_id: str,
        message: str,
        channels: List[str],
        user_contacts: Dict[str, str],
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Отправка уведомления с автоматическим fallback
        """
        notification_id = str(uuid.uuid4())
        results = {}
        
        # Сортировка каналов по приоритету
        sorted_channels = self._sort_by_priority(channels)
        
        for channel in sorted_channels:
            result = await self._send_with_fallback(
                channel=channel,
                message=message,
                user_contacts=user_contacts,
                max_retries=max_retries
            )
            results[channel] = result
            
            # Если хотя бы один канал успешен, можем остановиться
            if result['success']:
                break
        
        return {
            'notification_id': notification_id,
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'results': results,
            'overall_success': any(r['success'] for r in results.values())
        }
    
    async def _send_with_fallback(
        self,
        channel: str,
        message: str,
        user_contacts: Dict[str, str],
        max_retries: int
    ) -> Dict[str, Any]:
        """Отправка с fallback механизмом"""
        fallback_sequence = self.fallback_chain.get(channel, [channel])
        
        for attempt_channel in fallback_sequence:
            if attempt_channel not in user_contacts:
                continue
                
            provider = self.providers.get(attempt_channel)
            if not provider:
                continue
            
            # Проверка доступности провайдера
            if not await provider.check_availability():
                continue
            
            # Попытка отправки с retry
            for retry in range(max_retries):
                result = await provider.send(
                    recipient=user_contacts[attempt_channel],
                    message=message
                )
                
                if result.success:
                    return {
                        'success': True,
                        'channel_used': attempt_channel,
                        'original_channel': channel,
                        'attempts': retry + 1,
                        'message_id': result.message_id
                    }
                
                # Экспоненциальная задержка между попытками
                if retry < max_retries - 1:
                    await asyncio.sleep(2 ** retry)
        
        return {
            'success': False,
            'channel_used': None,
            'original_channel': channel,
            'error': 'All channels failed'
        }
    
    def _sort_by_priority(self, channels: List[str]) -> List[str]:
        """Сортировка каналов по приоритету (настраиваемая логика)"""
        priority_map = {'email': 1, 'telegram': 2, 'sms': 3}
        return sorted(channels, key=lambda x: priority_map.get(x, 99))
