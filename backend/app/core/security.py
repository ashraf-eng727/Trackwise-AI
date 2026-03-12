"""
Security utilities for authentication and authorization
JWT token handling and role-based access control
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings
from app.core.firebase import firebase_service
import logging

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer token
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )
    
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode JWT token"""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload
    except JWTError as e:
        logger.error(f"JWT decode error: {str(e)}")
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    """
    Dependency to get current authenticated user.
    Verifies Firebase ID token (or mock token in dev mode).
    """
    token = credentials.credentials

    # Verify Firebase / mock token
    decoded_token = firebase_service.verify_token(token)

    if not decoded_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user data from Firestore
    try:
        fs = firebase_service.get_firestore()
        user_ref = fs.collection('users').document(decoded_token['uid'])
        user_doc = user_ref.get()

        if user_doc.exists:
            user_data = user_doc.to_dict()
            user_data['uid'] = decoded_token['uid']
            
            # Fallback values for legacy/incomplete Firestore user profiles
            user_data.setdefault('role', 'customer')
            user_data.setdefault('phone', '')
            user_data.setdefault('name', 'User')
            user_data.setdefault('created_at', datetime.utcnow().isoformat())
            
            return user_data

        # In mock mode: auto-create a minimal user record so auth doesn't block
        if firebase_service.is_mock():
            mock_user = {
                "uid": decoded_token['uid'],
                "email": decoded_token.get('email', 'dev@example.com'),
                "name": "Dev User",
                "role": decoded_token.get('role', 'customer'),
                "phone": "",
                "created_at": datetime.utcnow().isoformat(),
            }
            user_ref.set(mock_user)
            return mock_user

        raise HTTPException(status_code=404, detail="User not found in database")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user data: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch user data")


async def get_current_customer(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Dependency to ensure current user is a customer
    """
    if current_user.get('role') != 'customer':
        raise HTTPException(
            status_code=403,
            detail="Access forbidden: Customer role required"
        )
    return current_user


async def get_current_delivery_person(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Dependency to ensure current user is a delivery person
    """
    if current_user.get('role') != 'delivery_person':
        raise HTTPException(
            status_code=403,
            detail="Access forbidden: Delivery person role required"
        )
    return current_user


async def get_current_admin(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Dependency to ensure current user is an admin
    """
    if current_user.get('role') != 'admin':
        raise HTTPException(
            status_code=403,
            detail="Access forbidden: Admin role required"
        )
    return current_user


def require_roles(*allowed_roles: str):
    """
    Decorator to require specific roles
    Usage: @require_roles('customer', 'delivery_person')
    """
    async def role_checker(
        current_user: dict = Depends(get_current_user)
    ) -> dict:
        user_role = current_user.get('role')
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access forbidden: Requires one of roles: {', '.join(allowed_roles)}"
            )
        return current_user
    
    return role_checker
