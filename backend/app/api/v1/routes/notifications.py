"""
Notification API Routes
FCM push notification management
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.notification_service import notification_service
from app.core.security import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class RegisterTokenRequest(BaseModel):
    fcm_token: str


class SendNotificationRequest(BaseModel):
    user_id: str
    title: str
    body: str
    data: dict = {}


@router.post("/register-token", summary="Save FCM device token for current user")
async def register_token(
    request: RegisterTokenRequest,
    current_user: dict = Depends(get_current_user),
):
    """Register/update the FCM push token for the authenticated user."""
    success = await notification_service.save_fcm_token(
        current_user["uid"], request.fcm_token
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to save FCM token")
    return {"message": "FCM token registered successfully"}


@router.post("/send", summary="Send a push notification to a user (delivery person / admin)")
async def send_notification(
    request: SendNotificationRequest,
    current_user: dict = Depends(get_current_user),
):
    """Send a targeted push notification (authorized users only)."""
    success = await notification_service.send_notification(
        user_id=request.user_id,
        title=request.title,
        body=request.body,
        data=request.data,
    )
    if not success:
        # Non-fatal — token may not be registered yet
        return {"message": "Notification could not be delivered (token not found or FCM error)"}
    return {"message": "Notification sent successfully"}


@router.get("/{user_id}", summary="Get notifications for a user")
async def get_notifications(
    user_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Get in-app notification list for the user (placeholder; extend with Firestore storage)."""
    if current_user["uid"] != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return {"notifications": [], "user_id": user_id}
