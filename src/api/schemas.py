from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from src.core.enums import NotificationChannel, NotificationStatus

class NotificationRequest(BaseModel):
    user_id: str = Field(
        ..., 
        description="Unique identifier for the user.",
        example="user-12345"
    )
    message: str = Field(
        ...,
        description="The content of the notification message.",
        example="Your order #12345 has been shipped!"
    )
    channels: List[NotificationChannel] = Field(
        ...,
        description="A list of channels through which to send the notification.",
        example=["email", "telegram"]
    )
    recipients: Optional[Dict[NotificationChannel, str]] = Field(
        None,
        description="A dictionary mapping channels to specific recipient addresses (e.g., email address or Telegram chat_id). If not provided, contacts will be fetched based on user_id.",
        example={"email": "customer@example.com", "telegram": "123456789"}
    )
    priority: int = Field(
        5,
        ge=1,
        le=10,
        description="Priority of the notification, from 1 (lowest) to 10 (highest).",
        example=7
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional dictionary for any extra data.",
        example={"order_id": 12345, "link": "https://example.com/orders/12345"}
    )
    
    @validator('channels')
    def validate_channels(cls, v):
        if not v:
            raise ValueError("At least one channel must be specified.")
        return v

class NotificationResponse(BaseModel):
    notification_id: str = Field(
        ..., 
        description="The unique ID of the notification task.",
        example="f47ac10b-58cc-4372-a567-0e02b2c3d479"
    )
    status: NotificationStatus = Field(
        ...,
        description="The initial status of the notification request.",
        example="pending"
    )
    created_at: datetime = Field(
        ...,
        description="The timestamp when the notification was created."
    )
    channels_status: Dict[str, str] = Field(
        ...,
        description="A dictionary showing the initial 'pending' status for each requested channel.",
        example={"email": "pending", "telegram": "pending"}
    )