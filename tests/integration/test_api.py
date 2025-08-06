import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import Mock, AsyncMock

@pytest.fixture
def client():
    return TestClient(app)

def test_send_notification_endpoint(client, mocker):
    """Интеграционный тест API endpoint"""
    mock_task = Mock()
    mock_task.id = "test_task_id"
    mocker.patch('src.tasks.notification_tasks.send_notification_task.delay', return_value=mock_task)
    
    mock_redis_client = Mock()
    mock_redis_client.setex = AsyncMock()
    mocker.patch('src.api.routes.redis_client', mock_redis_client)
    
    response = client.post("/api/v1/notifications", json={
        "user_id": "test_user",
        "message": "Test notification",
        "channels": ["email"],
        "priority": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'pending'
    assert data['notification_id'] == "test_task_id"
