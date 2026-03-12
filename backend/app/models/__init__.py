"""Models module initialization"""

from app.models.enums import (
    UserRole,
    ShipmentStatus,
    DeliveryPersonStatus,
    NotificationType,
    PackageType,
    ChatbotIntent
)

from app.models.schemas import (
    UserCreateModel,
    UserResponseModel,
    LoginRequestModel,
    LoginResponseModel,
    ShipmentCreateModel,
    ShipmentResponseModel,
    TrackingRequestModel,
    TrackingResponseModel,
    ETAPredictionModel,
    NotificationModel,
    ChatbotQueryModel,
    ChatbotResponseModel,
    MessageResponse,
    ErrorResponse
)

__all__ = [
    # Enums
    "UserRole",
    "ShipmentStatus",
    "DeliveryPersonStatus",
    "NotificationType",
    "PackageType",
    "ChatbotIntent",
    # Schemas
    "UserCreateModel",
    "UserResponseModel",
    "LoginRequestModel",
    "LoginResponseModel",
    "ShipmentCreateModel",
    "ShipmentResponseModel",
    "TrackingRequestModel",
    "TrackingResponseModel",
    "ETAPredictionModel",
    "NotificationModel",
    "ChatbotQueryModel",
    "ChatbotResponseModel",
    "MessageResponse",
    "ErrorResponse",
]
