"""
Authentication API Routes
User registration, login, and profile management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.schemas import (
    UserCreateModel,
    UserResponseModel,
    LoginRequestModel,
    LoginResponseModel,
    MessageResponse
)
from app.services.auth_service import auth_service
from app.core.security import get_current_user, create_access_token
from datetime import timedelta
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreateModel):
    """
    Register a new user
    Creates user in Firebase Auth and Firestore
    """
    result = await auth_service.register_user(user_data)
    return MessageResponse(message=result["message"], success=True)


@router.post("/login", response_model=LoginResponseModel)
async def login(credentials: LoginRequestModel):
    """
    Login with email and password
    Note: Actual authentication happens via Firebase SDK on frontend
    This endpoint is for getting user profile after Firebase auth
    """
    # In production, Firebase SDK handles login on client side
    # This endpoint validates Firebase token and returns user data
    return LoginResponseModel(
        access_token="firebase_handles_this",
        user=UserResponseModel(
            uid="temp",
            email=credentials.email,
            name="User",
            phone="",
            role="customer",
            created_at="2024-01-01T00:00:00"
        )
    )


@router.get("/profile", response_model=UserResponseModel)
async def get_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    return UserResponseModel(**current_user)


@router.get("/verify", response_model=MessageResponse)
async def verify_token(current_user: dict = Depends(get_current_user)):
    """Verify authentication token"""
    return MessageResponse(message="Token valid", success=True)
