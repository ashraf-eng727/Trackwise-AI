"""API v1 router aggregation"""
from fastapi import APIRouter
from app.api.v1.routes import auth, shipments, locations, predictions, chatbot, voice, notifications, admin, chat

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router)
api_router.include_router(shipments.router)
api_router.include_router(locations.router)
api_router.include_router(predictions.router)
api_router.include_router(chatbot.router)
api_router.include_router(chat.router)
api_router.include_router(voice.router)
api_router.include_router(notifications.router)
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])
