"""
Notification Service
Firebase Cloud Messaging (FCM) push notification integration
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class NotificationService:
    """FCM push notification service"""

    def __init__(self):
        self._messaging = None
        self._firestore = None

    def _get_messaging(self):
        """Lazy-load FCM messaging client"""
        if self._messaging is None:
            try:
                from firebase_admin import messaging
                self._messaging = messaging
            except Exception as e:
                logger.error(f"Failed to import firebase_admin.messaging: {e}")
        return self._messaging

    def _get_firestore(self):
        """Lazy-load Firestore client"""
        if self._firestore is None:
            try:
                from app.core.firebase import firebase_service
                self._firestore = firebase_service.get_firestore()
            except Exception as e:
                logger.error(f"Failed to get Firestore: {e}")
        return self._firestore

    async def get_user_fcm_token(self, user_id: str) -> Optional[str]:
        """Retrieve stored FCM token for a user from Firestore"""
        try:
            db = self._get_firestore()
            if not db:
                return None
            doc = db.collection("users").document(user_id).get()
            if doc.exists:
                return doc.to_dict().get("fcm_token")
        except Exception as e:
            logger.error(f"Failed to fetch FCM token for {user_id}: {e}")
        return None

    async def save_fcm_token(self, user_id: str, token: str) -> bool:
        """Save or update a user's FCM device token"""
        try:
            db = self._get_firestore()
            if not db:
                return False
            db.collection("users").document(user_id).set(
                {"fcm_token": token}, merge=True
            )
            logger.info(f"FCM token saved for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save FCM token: {e}")
            return False

    async def send_notification(
        self,
        user_id: str,
        title: str,
        body: str,
        data: dict = None,
    ) -> bool:
        """
        Send a push notification to a user via FCM.
        Looks up the user's FCM token and dispatches the message.
        Returns True on success, False on failure.
        """
        token = await self.get_user_fcm_token(user_id)
        if not token:
            logger.warning(f"No FCM token found for user {user_id}")
            return False

        return await self.send_to_token(token, title, body, data)

    async def send_to_token(
        self,
        token: str,
        title: str,
        body: str,
        data: dict = None,
    ) -> bool:
        """Send FCM push notification directly to a device token"""
        messaging = self._get_messaging()
        if not messaging:
            logger.warning("FCM messaging not available, skipping push notification")
            return False

        try:
            message = messaging.Message(
                notification=messaging.Notification(title=title, body=body),
                data={str(k): str(v) for k, v in (data or {}).items()},
                token=token,
                android=messaging.AndroidConfig(priority="high"),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(sound="default", badge=1)
                    )
                ),
            )
            response = messaging.send(message)
            logger.info(f"Push notification sent: {response}")
            return True
        except Exception as e:
            logger.error(f"Failed to send push notification: {e}")
            return False

    async def send_shipment_status_notification(
        self, customer_id: str, shipment_id: str, new_status: str
    ) -> bool:
        """Send a shipment status update push notification to the customer"""
        status_messages = {
            "created": ("Order Received 📦", f"Your shipment {shipment_id} has been registered."),
            "assigned": ("Driver Assigned 🏃", f"A delivery person has been assigned to shipment {shipment_id}."),
            "picked_up": ("Package Picked Up 🚚", f"Your shipment {shipment_id} has been picked up."),
            "out_for_delivery": ("Out for Delivery 🛣️", f"Your shipment {shipment_id} is on its way to your destination!"),
            "delivered": ("Delivered! ✅", f"Your shipment {shipment_id} has been delivered. Enjoy!"),
            "delayed": ("Delivery Delayed ⏳", f"Your shipment {shipment_id} is experiencing a delay. We apologize for the inconvenience."),
        }
        title, body = status_messages.get(new_status, ("Shipment Update", f"Status changed to {new_status}"))
        return await self.send_notification(
            user_id=customer_id,
            title=title,
            body=body,
            data={"shipment_id": shipment_id, "status": new_status},
        )

    async def send_tracking_enabled_notification(self, customer_id: str, shipment_id: str) -> bool:
        """Send a notification that live tracking has started"""
        return await self.send_notification(
            user_id=customer_id,
            title="Live Tracking Enabled 📍",
            body=f"Live GPS tracking is now available for your shipment ({shipment_id}). Check the map!",
            data={"shipment_id": shipment_id, "tracking_update": "true"},
        )

# Global singleton
notification_service = NotificationService()
