"""
Application Configuration
Centralized settings management using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # ==================== Firebase ====================
    firebase_admin_sdk_path: str = Field(
        default="./credentials/firebase-admin-sdk.json",
        description="Path to Firebase Admin SDK JSON file"
    )
    firebase_project_id: str = Field(
        ...,
        description="Firebase project ID"
    )
    firebase_database_url: str = Field(
        ...,
        description="Firebase Realtime Database URL"
    )
    
    # ==================== Google Maps ====================
    google_maps_api_key: str = Field(
        ...,
        description="Google Maps API key for backend"
    )
    
    # ==================== Weather API ====================
    weather_api_key: str = Field(
        ...,
        description="OpenWeatherMap API key"
    )
    
    # ==================== Application ====================
    environment: str = Field(
        default="development",
        description="Environment: development, staging, production"
    )
    api_base_url: str = Field(
        default="http://localhost:8000",
        description="API base URL"
    )
    secret_key: str = Field(
        ...,
        description="Secret key for JWT tokens"
    )
    algorithm: str = Field(
        default="HS256",
        description="JWT algorithm"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration in minutes"
    )
    
    # ==================== CORS ====================
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:19006",
            "exp://192.168.1.1:19000"
        ],
        description="Allowed CORS origins"
    )
    
    # ==================== ML Model ====================
    ml_model_path: str = Field(
        default="./trained_models/delivery_predictor.pkl",
        description="Path to trained ML model"
    )
    ml_metrics_path: str = Field(
        default="./trained_models/model_metrics.json",
        description="ML model metrics path"
    )
    
    # ==================== Settings ====================
    gps_update_frequency: int = Field(
        default=5,
        description="GPS update frequency in seconds"
    )
    eta_update_frequency: int = Field(
        default=5,
        description="ETA recalculation frequency in minutes"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def get_firebase_credentials_path(self) -> Path:
        """Get absolute path to Firebase credentials.
        Handles both absolute paths and relative paths (relative to backend root)."""
        # backend root = 3 levels up from this file: app/core/config.py -> backend/
        backend_root = Path(__file__).resolve().parent.parent.parent

        raw = self.firebase_admin_sdk_path.lstrip('./').lstrip('.\\\\')
        resolved = backend_root / raw

        return resolved
    
    def get_ml_model_path(self) -> Path:
        """Get absolute path to ML model"""
        base_dir = Path(__file__).resolve().parent.parent.parent
        return base_dir / self.ml_model_path
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"


# Global settings instance
settings = Settings()
