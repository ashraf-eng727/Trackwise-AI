"""
Location Tracking Service
Manages real-time GPS location updates using Firebase Realtime Database
"""
from datetime import datetime
from typing import Optional, Dict
from app.core.firebase import firebase_service
from app.models.schemas import LiveLocationModel
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class LocationService:
    """Location tracking service"""
    
    def __init__(self):
        self.realtime_db = firebase_service.get_realtime_db()
    
    async def update_location(
        self,
        delivery_person_id: str,
        location: LiveLocationModel,
        shipment_id: Optional[str] = None
    ) -> bool:
        """
        Update delivery person's live location
        Stores in Firebase Realtime Database for real-time updates
        """
        try:
            location_data = {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "heading": location.heading,
                "speed": location.speed,
                "timestamp": location.timestamp.isoformat(),
                "shipment_id": shipment_id
            }
            
            # Update in Realtime Database
            self.realtime_db.child('live_locations').child(delivery_person_id).set(location_data)
            
            logger.info(f"Updated location for delivery person: {delivery_person_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update location: {str(e)}")
            return False
    
    async def get_live_location(self, delivery_person_id: str) -> Optional[Dict]:
        """Get current live location of delivery person"""
        try:
            location_ref = self.realtime_db.child('live_locations').child(delivery_person_id)
            location_data = location_ref.get()
            
            return location_data if location_data else None
            
        except Exception as e:
            logger.error(f"Failed to get location: {str(e)}")
            return None
    
    async def clear_location(self, delivery_person_id: str) -> bool:
        """Clear delivery person's location (when offline)"""
        try:
            self.realtime_db.child('live_locations').child(delivery_person_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to clear location: {str(e)}")
            return False


# Global location service instance
location_service = LocationService()
