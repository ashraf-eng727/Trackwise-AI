"""
Authentication Service
User registration, login, and token management
"""
from datetime import datetime
from typing import Optional, Dict
from fastapi import HTTPException
from app.core.firebase import firebase_service
from app.core.security import get_password_hash
from app.models.schemas import UserCreateModel, UserResponseModel
from app.models.enums import UserRole
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Authentication service"""
    
    def __init__(self):
        self.firestore = firebase_service.get_firestore()
    
    async def register_user(self, user_data: UserCreateModel) -> Dict:
        """
        Register a new user
        Creates user in Firebase Auth and stores profile in Firestore
        """
        try:
            # Create user in Firebase Auth (returns real object or mock dict)
            firebase_user = firebase_service.create_user(
                email=user_data.email,
                password=user_data.password
            )

            # Handle both real Firebase object and mock dict
            uid = firebase_user.get('uid') if isinstance(firebase_user, dict) else firebase_user.uid
            email = firebase_user.get('email') if isinstance(firebase_user, dict) else firebase_user.email

            # Store user profile in Firestore
            user_profile = {
             "uid": uid,
             "email": email,
             "name": user_data.name,
             "phone": user_data.phone,
             "role": user_data.role.value if hasattr(user_data.role, "value") else user_data.role,
             "created_at": datetime.utcnow(),
             "profile_image": None
            }

            self.firestore.collection('users').document(uid).set(user_profile)

            logger.info(f"User registered successfully: {email}")

            return {
                "uid": uid,
                "email": email,
                "message": "User registered successfully"
            }

        except Exception as e:
            logger.error(f"Registration failed: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
    
    async def get_user_profile(self, uid: str) -> Optional[Dict]:
        """Get user profile from Firestore"""
        try:
            user_ref = self.firestore.collection('users').document(uid)
            user_doc = user_ref.get()
            
            if user_doc.exists:
                return user_doc.to_dict()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get user profile: {str(e)}")
            return None
    
    async def update_user_profile(self, uid: str, update_data: Dict) -> bool:
        """Update user profile"""
        try:
            user_ref = self.firestore.collection('users').document(uid)
            user_ref.update({
                **update_data,
                "updated_at": datetime.utcnow()
            })
            return True
        except Exception as e:
            logger.error(f"Failed to update user profile: {str(e)}")
            return False


# Global auth service instance
auth_service = AuthService()
