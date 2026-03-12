"""
Pydantic schemas for API request/response models
Complete data validation and serialization
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.enums import (
    UserRole, ShipmentStatus, DeliveryPersonStatus,
    NotificationType, PackageType, ChatbotIntent
)


# ==================== Location Models ====================

class LocationModel(BaseModel):
    """Geographic location"""
    name: Optional[str] = None    # Optional — falls back to address if not present
    address: Optional[str] = None  # Optional — admin-created shipments may not have this
    lat: float = Field(..., ge=-90, le=90, description="Latitude")
    lng: float = Field(..., ge=-180, le=180, description="Longitude")


class LiveLocationModel(BaseModel):
    """Live GPS location"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    heading: Optional[float] = Field(None, ge=0, lt=360)
    speed: Optional[float] = Field(None, ge=0)
    timestamp: datetime


# ==================== User Models ====================

class UserCreateModel(BaseModel):
    """Create new user"""
    email: EmailStr
    password: str = Field(..., min_length=6)
    name: str = Field(..., min_length=2)
    phone: str
    role: UserRole


class UserResponseModel(BaseModel):
    """User response"""
    uid: str
    email: str
    name: str
    phone: str
    role: UserRole
    created_at: datetime
    profile_image: Optional[str] = None


class LoginRequestModel(BaseModel):
    """Login request"""
    email: EmailStr
    password: str


class LoginResponseModel(BaseModel):
    """Login response"""
    access_token: str
    token_type: str = "Bearer"
    user: UserResponseModel


# ==================== Delivery Person Models ====================

class DeliveryPersonStatsModel(BaseModel):
    """Delivery person statistics"""
    total_deliveries: int = 0
    avg_rating: float = 0.0


class DeliveryPersonCreateModel(BaseModel):
    """Create delivery person profile"""
    user_id: str
    vehicle_type: str
    vehicle_number: str


class DeliveryPersonResponseModel(BaseModel):
    """Delivery person response"""
    id: str
    user_id: str
    vehicle_type: str
    vehicle_number: str
    status: DeliveryPersonStatus
    current_location: Optional[LocationModel] = None
    active_shipments: List[str] = []
    stats: DeliveryPersonStatsModel


# ==================== Package Models ====================

class PackageDetailsModel(BaseModel):
    """Package information"""
    weight: float = Field(..., gt=0, description="Weight in kg")
    type: PackageType
    description: str


# ==================== ETA Models ====================

class ETAModel(BaseModel):
    """Estimated time of arrival"""
    predicted_time: datetime
    confidence: float = Field(..., ge=0, le=1)
    last_updated: datetime


class ETAPredictionModel(BaseModel):
    """Complete ETA prediction response"""
    predicted_eta: datetime
    confidence_score: float = Field (..., ge=0, le=1)
    delay_probability: float = Field(..., ge=0, le=1)
    risk_score: int = Field(..., ge=0, le=100)
    summary: str
    confidence_interval: Dict[str, datetime]  # lower, upper


# ==================== Shipment Models ====================

class ShipmentTimestampsModel(BaseModel):
    """Shipment timestamps"""
    created: Optional[datetime] = None
    picked_up: Optional[datetime] = None
    delivered: Optional[datetime] = None


class ShipmentCreateModel(BaseModel):
    """Create new shipment"""
    customer_id: str
    origin: LocationModel
    destination: LocationModel
    package_details: PackageDetailsModel


class ShipmentUpdateStatusModel(BaseModel):
    """Update shipment status"""
    status: ShipmentStatus


class AssignDeliveryRequestModel(BaseModel):
    """Assign delivery person via QR"""
    shipment_id: str


class TrackingPermissionUpdateModel(BaseModel):
    """Toggle real-time tracking"""
    tracking_enabled: bool


class ShipmentResponseModel(BaseModel):
    """Complete shipment response — flexible to handle both legacy and admin-created shipments"""
    model_config = {"extra": "allow"}   # Forward-compat: don't crash on unknown fields
    shipment_id: str
    qr_code: Optional[str] = None
    customer_id: Optional[str] = None
    delivery_person_id: Optional[str] = None
    status: Optional[ShipmentStatus] = None
    origin: Optional[LocationModel] = None
    destination: Optional[LocationModel] = None
    package_details: Optional[PackageDetailsModel] = None
    eta: Optional[ETAModel] = None
    timestamps: Optional[ShipmentTimestampsModel] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    progress: float = Field(default=0, ge=0, le=100)
    current_location: Optional[LiveLocationModel] = None
    tracking_enabled: bool = False


# ==================== Notification Models ====================

class NotificationModel(BaseModel):
    """Notification"""
    id: str
    user_id: str
    shipment_id: str
    type: NotificationType
    title: str
    message: str
    read: bool = False
    created_at: datetime


class NotificationCreateModel(BaseModel):
    """Create notification"""
    user_id: str
    shipment_id: str
    type: NotificationType
    title: str
    message: str


# ==================== Chatbot Models ====================

class ChatbotQueryModel(BaseModel):
    """Chatbot query request"""
    query: str
    user_id: str
    tracking_id: Optional[str] = None


class ChatbotResponseModel(BaseModel):
    """Chatbot response"""
    response: str
    intent: ChatbotIntent
    confidence: float = Field(..., ge=0, le=1)
    entities: Dict[str, Any] = {}


# ==================== Voice Models ====================

class VoiceCommandModel(BaseModel):
    """Voice command request"""
    transcript: str
    user_id: str


class VoiceResponseModel(BaseModel):
    """Voice response"""
    text_response: str
    audio_url: Optional[str] = None
    intent: ChatbotIntent
    confidence: float


# ==================== QR Code Models ====================

class QRCodeValidationModel(BaseModel):
    """QR code validation"""
    qr_code: str


class AssignDeliveryRequestModel(BaseModel):
    """Delivery assignment via QR scan"""
    shipment_id: str


class QRCodeResponseModel(BaseModel):
    """QR code response"""
    valid: bool
    shipment_id: Optional[str] = None
    message: str


# ==================== Tracking Models ====================

class AdminCreateShipmentModel(BaseModel):
    """Payload for admins creating an order with product info"""
    product_name: str
    product_description: str
    product_weight: str
    customer_email: str
    delivery_address: str
    product_image_base64: Optional[str] = None
class TrackingRequestModel(BaseModel):
    """Track shipment by ID"""
    tracking_id: str


class TrackingResponseModel(BaseModel):
    """Tracking details"""
    shipment: ShipmentResponseModel
    live_location: Optional[LiveLocationModel] = None
    eta_prediction: Optional[ETAPredictionModel] = None
    notifications: List[NotificationModel] = []


# ==================== Prediction Models ====================

class ETAPredictionRequestModel(BaseModel):
    """Request ETA prediction"""
    shipment_id: str
    current_location: Optional[LiveLocationModel] = None


# ==================== General Response Models ====================

class MessageResponse(BaseModel):
    """Simple message response"""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Error response"""
    detail: str
    error_code: Optional[str] = None


# ==================== Models __init__ ====================

class ModelsConfig(BaseModel):
    """Configuration for models"""
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
