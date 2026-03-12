"""
Shipment Service
Handles shipment CRUD operations, QR code generation, and status management
"""
from datetime import datetime
from typing import Optional, List, Dict
import uuid
from app.core.firebase import firebase_service
from app.models.schemas import ShipmentCreateModel, ShipmentResponseModel, LocationModel
from app.models.enums import ShipmentStatus
from app.services.notification_service import notification_service
from app.utils.qr_generator import generate_qr_code as generate_qr_file
import logging

logger = logging.getLogger(__name__)


class ShipmentService:
    """Shipment management service"""
    
    def __init__(self):
        self.firestore = firebase_service.get_firestore()
    
    def generate_qr_code(self, shipment_id: str) -> str:
        """
        Generate a QR code PNG file for the shipment.
        Returns path like 'qrcodes/TRK1234.png' stored in Firestore.
        The file is served via FastAPI static mount at /qrcodes/<id>.png
        """
        return generate_qr_file(shipment_id)
    
    async def create_shipment(self, shipment_data: ShipmentCreateModel, delivery_person_id: str) -> Dict:
        """Create a new shipment"""
        try:
            # Generate unique shipment ID
            shipment_id = f"TRK{str(uuid.uuid4().int)[:6]}"
            
            # Generate QR code
            qr_code = self.generate_qr_code(shipment_id)
            
            # Create shipment document
            shipment = {
                "shipment_id": shipment_id,
                "qr_code": qr_code,
                "customer_id": shipment_data.customer_id,
                "delivery_person_id": delivery_person_id,
                "status": ShipmentStatus.CREATED.value,
                "origin": shipment_data.origin.dict(),
                "destination": shipment_data.destination.dict(),
                "package_details": shipment_data.package_details.dict(),
                "eta": None,
                "timestamps": {
                    "created": datetime.utcnow().isoformat(),
                    "picked_up": None,
                    "delivered": None
                },
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "progress": 0,
                "tracking_enabled": False,
                "notifications": []
            }
            
            # Save to Firestore
            self.firestore.collection('shipments').document(shipment_id).set(shipment)
            
            logger.info(f"Shipment created: {shipment_id}")
            
            return shipment
            
        except Exception as e:
            logger.error(f"Shipment creation failed: {str(e)}")
            raise
    
    async def get_shipment(self, shipment_id: str) -> Optional[Dict]:
        """Get shipment by ID"""
        try:
            doc = self.firestore.collection('shipments').document(shipment_id).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Failed to get shipment: {str(e)}")
            return None
    
    async def update_shipment_status(self, shipment_id: str, status: ShipmentStatus) -> bool:
        """Update shipment status"""
        try:
            update_data = {
                "status": status.value,
                "updated_at": datetime.utcnow()
            }
            
            # Update timestamps based on status
            if status == ShipmentStatus.PICKED_UP:
                update_data["timestamps.picked_up"] = datetime.utcnow()
            elif status == ShipmentStatus.DELIVERED:
                update_data["timestamps.delivered"] = datetime.utcnow()
                update_data["progress"] = 100
            
            self.firestore.collection('shipments').document(shipment_id).update(update_data)

            # Fetch customer_id to send push notification
            try:
                doc = self.firestore.collection('shipments').document(shipment_id).get()
                if doc.exists:
                    customer_id = doc.to_dict().get('customer_id')
                    if customer_id:
                        await notification_service.send_shipment_status_notification(
                            customer_id=customer_id,
                            shipment_id=shipment_id,
                            new_status=status.value,
                        )
            except Exception as notify_err:
                logger.warning(f"Push notification failed (non-fatal): {notify_err}")

            return True
            
        except Exception as e:
            logger.error(f"Failed to update status: {str(e)}")
            return False
    
    async def get_customer_shipments(self, customer_id: str) -> List[Dict]:
        """Get all shipments for a customer"""
        try:
            docs = self.firestore.collection('shipments').where('customer_id', '==', customer_id).stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            logger.error(f"Failed to get customer shipments: {str(e)}")
            return []
    
    async def get_delivery_person_shipments(self, delivery_person_id: str) -> List[Dict]:
        """Get all shipments for a delivery person"""
        try:
            docs = self.firestore.collection('shipments').where('delivery_person_id', '==', delivery_person_id).stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            logger.error(f"Failed to get delivery person shipments: {str(e)}")
            return []
            
    async def assign_delivery(self, shipment_id: str, delivery_person_id: str) -> bool:
        """Assign an existing shipment to a specific driver"""
        try:
            doc_ref = self.firestore.collection('shipments').document(shipment_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return False
                
            shipment_data = doc.to_dict()
            if shipment_data.get("delivery_person_id") and shipment_data.get("delivery_person_id") != delivery_person_id:
                  logger.warning(f"Shipment {shipment_id} already assigned to another driver.")
                  # Allow reassignment for testing purposes based on requirement
                  
            update_data = {
                "delivery_person_id": delivery_person_id,
                "status": ShipmentStatus.ASSIGNED.value,
                "updated_at": datetime.utcnow()
            }
            
            doc_ref.update(update_data)
            
            # Send notification
            customer_id = shipment_data.get('customer_id')
            if customer_id:
                try:
                    await notification_service.send_shipment_status_notification(
                        customer_id=customer_id,
                        shipment_id=shipment_id,
                        new_status=ShipmentStatus.ASSIGNED.value,
                    )
                except Exception as notify_err:
                    logger.warning(f"Failed to send assignment notification: {notify_err}")
                
            return True
        except Exception as e:
            logger.error(f"Failed to assign delivery: {str(e)}")
            return False

    async def start_delivery(self, shipment_id: str, delivery_person_id: str) -> bool:
        """Mark shipment as out_for_delivery and enable GPS tracking"""
        try:
            doc_ref = self.firestore.collection('shipments').document(shipment_id)
            doc = doc_ref.get()

            if not doc.exists:
                return False

            shipment_data = doc.to_dict()
            if shipment_data.get("delivery_person_id") != delivery_person_id:
                logger.warning(f"Driver {delivery_person_id} tried to start unassigned shipment {shipment_id}.")
                return False

            doc_ref.update({
                "status": ShipmentStatus.OUT_FOR_DELIVERY.value,
                "tracking_enabled": True,
                "timestamps.picked_up": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })

            # Notify customer
            customer_id = shipment_data.get('customer_id')
            if customer_id:
                try:
                    await notification_service.send_shipment_status_notification(
                        customer_id=customer_id,
                        shipment_id=shipment_id,
                        new_status=ShipmentStatus.OUT_FOR_DELIVERY.value,
                    )
                    await notification_service.send_tracking_enabled_notification(
                        customer_id=customer_id,
                        shipment_id=shipment_id
                    )
                except Exception as notify_err:
                    logger.warning(f"Notification error on start: {notify_err}")

            return True
        except Exception as e:
            logger.error(f"Failed to start delivery: {str(e)}") 
            return False

    async def complete_delivery(self, shipment_id: str, delivery_person_id: str) -> bool:
        """Mark shipment as delivered via QR scan"""
        try:
            doc_ref = self.firestore.collection('shipments').document(shipment_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return False
                
            shipment_data = doc.to_dict()
            if shipment_data.get("delivery_person_id") != delivery_person_id:
                logger.warning(f"Driver {delivery_person_id} attempted to complete unassigned shipment {shipment_id}.")
                return False
                  
            update_data = {
                "status": ShipmentStatus.DELIVERED.value,
                "timestamps.delivered": datetime.utcnow(),
                "progress": 100,
                "tracking_enabled": False, # Tracking ceases upon completion
                "updated_at": datetime.utcnow()
            }
            
            doc_ref.update(update_data)
            
            # Send completion notification
            customer_id = shipment_data.get('customer_id')
            if customer_id:
                try:
                    await notification_service.send_shipment_status_notification(
                        customer_id=customer_id,
                        shipment_id=shipment_id,
                        new_status=ShipmentStatus.DELIVERED.value,
                    )
                except Exception as notify_err:
                    logger.warning(f"Failed to send completion notification: {notify_err}")
                
            return True
        except Exception as e:
            logger.error(f"Failed to complete delivery: {str(e)}")
            return False

    async def update_tracking_permission(self, shipment_id: str, delivery_person_id: str, enabled: bool) -> bool:
        """Toggle tracking permissions"""
        try:
            doc_ref = self.firestore.collection('shipments').document(shipment_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return False
                
            shipment_data = doc.to_dict()
            if shipment_data.get("delivery_person_id") != delivery_person_id:
                  logger.warning(f"Driver {delivery_person_id} tried to update tracking for unowned shipment {shipment_id}.")
                  return False
                  
            doc_ref.update({
                "tracking_enabled": enabled,
                "updated_at": datetime.utcnow()
            })
            
            # Optionally trigger notification for customer
            if enabled and shipment_data.get('customer_id'):
                try:
                    await notification_service.send_tracking_enabled_notification(
                        customer_id=shipment_data.get('customer_id'),
                        shipment_id=shipment_id
                    )
                except Exception as notify_err:
                    logger.warning(f"Notification error: {notify_err}")
                    
            return True
        except Exception as e:
            logger.error(f"Failed to update tracking permission: {str(e)}")
            return False
    
    async def validate_qr_code(self, qr_data: str) -> Optional[str]:
        """Validate QR code and return shipment ID"""
        # QR code data is the shipment ID
        shipment = await self.get_shipment(qr_data)
        return qr_data if shipment else None


# Global shipment service instance
shipment_service = ShipmentService()
