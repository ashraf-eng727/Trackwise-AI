"""
Enumerations for database models
"""
from enum import Enum


class UserRole(str, Enum):
    """User roles in the system"""
    CUSTOMER = "customer"
    DELIVERY_PERSON = "delivery_person"
    ADMIN = "admin"


class ShipmentStatus(str, Enum):
    """Shipment status lifecycle"""
    CREATED = "created"
    AT_HUB = "at_hub"
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    DELAYED = "delayed"
    CANCELLED = "cancelled"


class DeliveryPersonStatus(str, Enum):
    """Delivery person availability status"""
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"


class NotificationType(str, Enum):
    """Types of notifications"""
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELAY = "delay"
    DELIVERED = "delivered"
    STATUS_UPDATE = "status_update"


class PackageType(str, Enum):
    """Package shipping types"""
    EXPRESS = "express"
    STANDARD = "standard"
    ECONOMY = "economy"


class ChatbotIntent(str, Enum):
    """NLP chatbot intent types"""
    TRACK_SHIPMENT = "track_shipment"
    QUERY_ETA = "query_eta"
    CHECK_STATUS = "check_status"
    EXPLAIN_DELAY = "explain_delay"
    GENERAL_QUERY = "general_query"
