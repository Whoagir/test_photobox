import pytest
from unittest.mock import Mock, AsyncMock, patch
from src.services.notification_manager import NotificationManager
from src.services.providers.base import NotificationResult

@pytest.fixture
def mock_providers():
    """Фикстура с мок-провайдерами"""
    email_provider = Mock()
    email_provider.send = AsyncMock(return_value=NotificationResult(
        success=True,
        channel="email",
        message_id="test-123"
    ))
    email_provider.check_availability = AsyncMock(return_value=True)
    
    sms_provider = Mock()
    sms_provider.send = AsyncMock(return_value=NotificationResult(
        success=False,
        channel="sms",
        error="Service unavailable"
    ))
    sms_provider.check_availability = AsyncMock(return_value=False)
    
    return {
        'email': email_provider,
        'sms': sms_provider
    }

@pytest.mark.asyncio
async def test_successful_notification(mock_providers):
    """Тест успешной отправки уведомления"""
    manager = NotificationManager(mock_providers)
    
    result = await manager.send_notification(
        user_id="user123",
        message="Test message",
        channels=['email'],
        user_contacts={'email': 'test@example.com'}
    )
    
    assert result['overall_success'] is True
    assert result['results']['email']['success'] is True
    mock_providers['email'].send.assert_called_once()

@pytest.mark.asyncio
async def test_fallback_mechanism(mock_providers):
    """Тест fallback механизма при недоступности основного канала"""
    # SMS недоступен, должен переключиться на email
    manager = NotificationManager(mock_providers)
    
    result = await manager.send_notification(
        user_id="user123",
        message="Test message",
        channels=['sms'],
        user_contacts={
            'sms': '+1234567890',
            'email': 'test@example.com'
        }
    )
    
    assert result['results']['sms']['channel_used'] == 'email'
    assert result['overall_success'] is True
