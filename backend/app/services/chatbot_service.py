"""
Chatbot Service
NLP-based intent classification and response generation
"""
from typing import Dict, List
from datetime import datetime
import re
import math
import logging
from app.models.enums import ChatbotIntent
from app.core.firebase import firebase_service
from app.services.weather_service import get_weather, get_weather_eta_multiplier

logger = logging.getLogger(__name__)

class ChatbotService:
    """NLP chatbot service"""
    
    def __init__(self):
        self.firestore = firebase_service.get_firestore()
        self.intents = {
            ChatbotIntent.TRACK_SHIPMENT: [
                "where is my order", "track", "location", "find my package"
            ],
            ChatbotIntent.QUERY_ETA: [
                "when will it arrive", "delivery time", "eta", "how long"
            ],
            ChatbotIntent.CHECK_STATUS: [
                "status", "what's happening", "update", "current status"
            ],
            ChatbotIntent.EXPLAIN_DELAY: [
                "why delayed", "late", "delay reason", "what happened"
            ],
            ChatbotIntent.GENERAL_QUERY: [
                "help", "hi", "hello", "thank you"
            ]
        }
    
    async def process_query(self, query: str, user_id: str, tracking_id: str = None, history: List[Dict] = None) -> Dict:
        """
        Process user query and generate response
        
        Returns:
            - response: Natural language response
            - intent: Detected intent
            - confidence: Confidence score
            - entities: Extracted entities
        """
        query_lower = query.lower()
        
        # Use externally supplied session history if provided (new chat system)
        # Otherwise fall back to Firestore chat_sessions store
        if history is not None:
            chat_history = history
        else:
            chat_history = await self._get_chat_history(user_id)
        
        # Extract tracking ID if present, otherwise fallback to recent history
        extracted_tracking_id = self._extract_tracking_id(query)
        tracking_id = tracking_id or extracted_tracking_id or self._infer_tracking_id_from_context(chat_history)
        
        # Classify intent
        intent, confidence = self._classify_intent(query_lower)
        
        # Adjust intent using history if current intent is general but history implies follow-up
        if intent == ChatbotIntent.GENERAL_QUERY and chat_history:
             intent = self._infer_intent_from_context(chat_history, query_lower)
        
        # Generate response based on intent
        response = await self._generate_response(intent, tracking_id, user_id)
        
        # Save interaction to DB
        await self._save_interaction(user_id, query, response, intent.value, tracking_id)
        
        return {
            "response": response,
            "intent": intent,
            "confidence": confidence,
            "entities": {"tracking_id": tracking_id} if tracking_id else {}
        }
        
    async def _get_chat_history(self, user_id: str, limit: int = 5) -> List[Dict]:
        """Fetch the last N messages for a user"""
        try:
             docs = self.firestore.collection('chat_sessions').document(user_id).collection('messages') \
                    .order_by('timestamp', direction='DESCENDING').limit(limit).stream()
             return [doc.to_dict() for doc in docs][::-1] # Reverse to chronological
        except Exception as e:
             logger.error(f"Failed to fetch chat history: {str(e)}")
             return []
             
    async def _save_interaction(self, user_id: str, user_message: str, ai_response: str, intent: str, tracking_id: str):
        """Save chat turn to Firestore"""
        try:
             messages_ref = self.firestore.collection('chat_sessions').document(user_id).collection('messages')
             
             # Save User message
             messages_ref.add({
                 "role": "user",
                 "content": user_message,
                 "timestamp": datetime.utcnow()
             })
             
             # Save AI response
             messages_ref.add({
                 "role": "assistant",
                 "content": ai_response,
                 "intent": intent,
                 "tracking_id": tracking_id,
                 "timestamp": datetime.utcnow()
             })
        except Exception as e:
             logger.error(f"Failed to save chat interaction: {str(e)}")
    
    def _classify_intent(self, query: str) -> tuple:
        """Classify user intent"""
        max_score = 0
        detected_intent = ChatbotIntent.GENERAL_QUERY
        
        for intent, keywords in self.intents.items():
            score = sum(1 for keyword in keywords if keyword in query)
            if score > max_score:
                max_score = score
                detected_intent = intent
        
        confidence = min(0.95, max(0.5, max_score / 3))
        return detected_intent, confidence
    
    def _extract_tracking_id(self, query: str) -> str:
        """Extract tracking ID from query"""
        # Pattern: TRK followed by 6 digits
        match = re.search(r'TRK\d{6}', query, re.IGNORECASE)
        return match.group(0).upper() if match else None
        
    def _infer_tracking_id_from_context(self, history: List[Dict]) -> str:
        """Find the most recent tracking ID discussed in chat history"""
        for msg in reversed(history):
            if msg.get("role") == "assistant" and msg.get("tracking_id"):
                return msg.get("tracking_id")
            elif msg.get("role") == "user":
                 extracted = self._extract_tracking_id(msg.get("content", ""))
                 if extracted: return extracted
        return None
        
    def _infer_intent_from_context(self, history: List[Dict], current_query: str) -> ChatbotIntent:
        """If user says 'where is it', infer intent based on the last transaction"""
        if "it" in current_query or "that" in current_query:
            for msg in reversed(history):
                # If the last thing we talked about was an ETA, "where is it" means location
                if msg.get("intent") in [ChatbotIntent.QUERY_ETA.value, ChatbotIntent.CHECK_STATUS.value]:
                    return ChatbotIntent.TRACK_SHIPMENT
        return ChatbotIntent.GENERAL_QUERY
    
    async def _generate_response(self, intent: ChatbotIntent, tracking_id: str, user_id: str) -> str:
        """Generate response based on intent, fetching live shipment + location data"""
        if intent == ChatbotIntent.TRACK_SHIPMENT:
            if tracking_id:
                location_info = await self._get_driver_location_context(tracking_id)
                return f"📦 Your package **{tracking_id}** is {location_info}."
            else:
                return "Please provide your tracking ID to track your shipment. It should look like TRK123456."

        elif intent == ChatbotIntent.QUERY_ETA:
            if tracking_id:
                location_info = await self._get_driver_location_context(tracking_id)
                return f"🕐 For shipment **{tracking_id}**: {location_info}. Use the map for a live view!"
            else:
                return "To provide an accurate ETA, please share your tracking ID."

        elif intent == ChatbotIntent.CHECK_STATUS:
            if tracking_id:
                return await self._get_shipment_status_response(tracking_id)
            else:
                return "Please provide your tracking ID to check the status."

        elif intent == ChatbotIntent.EXPLAIN_DELAY:
            return "Common delay causes include heavy traffic, weather conditions, or high package volume. Please share your tracking ID for specific details."

        else:  # GENERAL_QUERY
            return "👋 I'm your shipment assistant! Ask me to track your order, check delivery time, or get status updates. Just provide your tracking ID (TRK + 6 digits)."

    async def _get_shipment_status_response(self, tracking_id: str) -> str:
        """Fetch shipment from Firestore and return a status message"""
        try:
            doc = self.firestore.collection('shipments').document(tracking_id).get()
            if not doc.exists:
                return f"I couldn't find a shipment with ID **{tracking_id}**. Please double-check your tracking number."
            data = doc.to_dict()
            status = data.get('status', 'unknown').replace('_', ' ').title()
            return f"📦 Shipment **{tracking_id}** is currently **{status}**."
        except Exception as e:
            logger.error(f"Status fetch error: {e}")
            return f"I couldn't retrieve the status for shipment {tracking_id} right now."

    async def _get_driver_location_context(self, tracking_id: str) -> str:
        """Fetch shipment + driver location + weather, return human-readable context string"""
        try:
            doc = self.firestore.collection('shipments').document(tracking_id).get()
            if not doc.exists:
                return f"not found in our system (ID: {tracking_id})"

            data = doc.to_dict()
            status = data.get('status', 'unknown').replace('_', ' ').title()
            driver_id = data.get('delivery_person_id')

            if not driver_id:
                return f"currently **{status}** and awaiting driver assignment"

            try:
                loc_doc = self.firestore.collection('live_locations').document(driver_id).get()
                if loc_doc.exists:
                    loc = loc_doc.to_dict()
                    dest = data.get('destination', {})
                    lat, lng = loc.get('latitude'), loc.get('longitude')
                    dest_lat, dest_lng = dest.get('lat'), dest.get('lng')

                    if lat and dest_lat:
                        # Haversine distance
                        R = 6371
                        dlat = math.radians(dest_lat - lat)
                        dlng = math.radians(dest_lng - lng)
                        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat)) * math.cos(math.radians(dest_lat)) * math.sin(dlng/2)**2
                        dist_km = round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 1)

                        # Fetch weather at driver's current position
                        weather = await get_weather(lat, lng)
                        multiplier = get_weather_eta_multiplier(weather)
                        eta_minutes = round((dist_km / 0.5) * multiplier)  # 30km/h base

                        # Build response
                        response = f"**{status}**, approximately **{dist_km} km away** — estimated arrival in **{eta_minutes} minutes**"
                        if weather:
                            emoji = "🌧️" if weather.get('is_bad_weather') else "☀️"
                            response += f". {emoji} {weather['description']} ({weather['temperature']}°C)"
                            if weather.get('is_bad_weather'):
                                response += " — slight delays possible"
                        return response
            except Exception:
                pass

            return f"currently **{status}** and being handled by your delivery person"
        except Exception as e:
            logger.error(f"Driver location context error: {e}")
            return "currently being processed"


# Global chatbot service instance
chatbot_service = ChatbotService()
