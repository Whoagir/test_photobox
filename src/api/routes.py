from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from typing import Dict, Any
import redis.asyncio as redis
from src.api.schemas import NotificationRequest, NotificationResponse
from src.tasks.notification_tasks import send_notification_task
from src.core.enums import NotificationStatus
from datetime import datetime
import json
import logging
from src.core.config import get_providers

router = APIRouter(prefix="/api/v1", tags=["Notifications"])
logger = logging.getLogger(__name__)

# This should be configured properly, e.g., from environment variables
redis_client = redis.from_url("redis://localhost:6379", decode_responses=True)

async def get_mock_user_contacts(user_id: str) -> Dict[str, str]:
    """
    Returns mock contact details for a user.
    In a real application, this would fetch data from a database.
    """
    logger.info(f"Fetching mock contacts for user_id: {user_id}")
    return {
        "email": "mock.user@example.com",
        "sms": "+15005550006",  # Mock number for Twilio
        "telegram": "123456789" # Mock chat_id
    }

@router.post(
    "/notifications", 
    response_model=NotificationResponse,
    summary="Send a new notification",
    description="Accepts a notification request and queues it for sending through one or more channels. "
                "You can either provide specific recipient details for each channel or let the system "
                "look them up based on the `user_id`."
)
async def send_notification(
    request: NotificationRequest,
    background_tasks: BackgroundTasks
):
    """
    This endpoint performs the following actions:
    1.  Determines the recipient contacts: uses `request.recipients` if provided, otherwise falls back to mock contacts based on `user_id`.
    2.  Validates that contacts exist for all requested channels.
    3.  Dispatches an asynchronous task to Celery for processing.
    4.  Returns a response immediately with a task ID for status tracking.
    """
    try:
        # 1. Determine contacts to use
        if request.recipients:
            user_contacts = {k.value: v for k, v in request.recipients.items()}
        else:
            user_contacts = await get_mock_user_contacts(request.user_id)
        
        # 2. Validate that contacts are available for the requested channels
        missing_channels = [
            ch.value for ch in request.channels 
            if ch.value not in user_contacts
        ]
        if missing_channels:
            raise HTTPException(
                status_code=400,
                detail=f"Recipient contact information missing for channels: {', '.join(missing_channels)}"
            )
        
        # 3. Dispatch the task to Celery
        task = send_notification_task.delay(
            user_id=request.user_id,
            message=request.message,
            channels=[ch.value for ch in request.channels],
            user_contacts=user_contacts
        )
        
        # 4. Save initial status to Redis
        notification_data = {
            'notification_id': task.id,
            'status': 'pending',
            'channels_status': {ch.value: 'pending' for ch in request.channels}
        }
        
        await redis_client.setex(
            f"notification:{task.id}",
            3600,  # TTL 1 hour
            json.dumps(notification_data)
        )
        
        return NotificationResponse(
            notification_id=task.id,
            status=NotificationStatus.PENDING,
            created_at=datetime.utcnow(),
            channels_status=notification_data['channels_status']
        )
        
    except HTTPException as http_exc:
        # Re-raise HTTPException to let FastAPI handle it
        raise http_exc
    except Exception as e:
        logger.error(f"Error sending notification for user {request.user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="An internal error occurred while processing the notification.")

@router.get(
    "/notifications/{notification_id}",
    summary="Get notification status",
    description="Retrieves the current status of a notification task by its ID. The status is cached in Redis."
)
async def get_notification_status(notification_id: str):
    """
    Fetches the notification status from the Redis cache.
    Returns a 404 error if the notification ID is not found.
    """
    data = await redis_client.get(f"notification:{notification_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Notification not found or has expired.")
    return json.loads(data)

@router.get(
    "/health",
    summary="Perform a health check",
    description="Checks the availability of the service and its downstream notification providers (e.g., SendGrid, Telegram)."
)
async def health_check():
    """
    Iterates through all configured providers and calls their `check_availability` method.
    Returns an aggregated status.
    """
    providers = get_providers()
    if not providers:
        return {'status': 'degraded', 'providers': {}, 'timestamp': datetime.utcnow().isoformat()}

    providers_status = {}
    for name, provider in providers.items():
        providers_status[name] = await provider.check_availability()
    
    overall_status = 'healthy' if all(providers_status.values()) else 'degraded'
    
    return {
        'status': overall_status,
        'providers': providers_status,
        'timestamp': datetime.utcnow().isoformat()
    }
