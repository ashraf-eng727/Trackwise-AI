"""
Chatbot API Routes
NLP-powered conversational interface
"""
from fastapi import APIRouter, Depends
from app.models.schemas import ChatbotQueryModel, ChatbotResponseModel
from app.services.chatbot_service import chatbot_service
from app.core.security import get_current_user

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


@router.post("/query", response_model=ChatbotResponseModel)
async def process_chatbot_query(
    query: ChatbotQueryModel,
    current_user: dict = Depends(get_current_user)
):
    """
    Process natural language query
    Supports tracking, ETA, status, and delay queries
    """
    result = await chatbot_service.process_query(
        query=query.query,
        user_id=query.user_id,
        tracking_id=query.tracking_id
    )
    
    return ChatbotResponseModel(**result)
