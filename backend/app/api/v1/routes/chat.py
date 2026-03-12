"""
Chat API Routes
ChatGPT-style session-based chat with persistent history
"""
from fastapi import APIRouter, Depends, HTTPException
from app.core.security import get_current_user
from app.core.firebase import firebase_service
from app.services.chatbot_service import chatbot_service
from datetime import datetime
import uuid

router = APIRouter(prefix="/chat", tags=["Chat"])


def _sessions_ref(db):
    return db.collection("chat_sessions")


def _messages_ref(db):
    return db.collection("chat_messages")


# ─────────────────────────────────────────────────────────────
# Sessions
# ─────────────────────────────────────────────────────────────

@router.post("/session")
async def create_session(
    payload: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new chat session"""
    db = firebase_service.get_firestore()
    session_id = str(uuid.uuid4())
    title = payload.get("title", "New Chat")
    now = datetime.utcnow().isoformat()

    session_data = {
        "session_id": session_id,
        "user_id": current_user["uid"],
        "title": title,
        "created_at": now,
        "updated_at": now,
    }
    _sessions_ref(db).document(session_id).set(session_data)
    return session_data


@router.get("/sessions")
async def list_sessions(current_user: dict = Depends(get_current_user)):
    """List all sessions for the current user, newest first"""
    db = firebase_service.get_firestore()
    docs = (
        _sessions_ref(db)
        .where("user_id", "==", current_user["uid"])
        .stream()
    )
    sessions = [doc.to_dict() for doc in docs]
    # Sort by updated_at descending (newest first)
    sessions.sort(key=lambda s: s.get("updated_at", ""), reverse=True)
    return sessions


@router.get("/session/{session_id}")
async def get_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Get a session and its full message history"""
    db = firebase_service.get_firestore()

    session_doc = _sessions_ref(db).document(session_id).get()
    if not session_doc.exists:
        raise HTTPException(status_code=404, detail="Session not found")

    session = session_doc.to_dict()
    if session["user_id"] != current_user["uid"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Load messages — sort in Python to avoid needing a Firestore composite index
    msg_docs = (
        _messages_ref(db)
        .where("session_id", "==", session_id)
        .stream()
    )
    messages = sorted(
        [doc.to_dict() for doc in msg_docs],
        key=lambda m: m.get("timestamp", "")
    )

    return {"session": session, "messages": messages}


@router.put("/session/{session_id}")
async def rename_session(
    session_id: str,
    payload: dict,
    current_user: dict = Depends(get_current_user)
):
    """Rename a chat session"""
    db = firebase_service.get_firestore()
    doc = _sessions_ref(db).document(session_id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Session not found")
    if doc.to_dict()["user_id"] != current_user["uid"]:
        raise HTTPException(status_code=403, detail="Access denied")

    new_title = payload.get("title", "Chat")
    _sessions_ref(db).document(session_id).update({
        "title": new_title,
        "updated_at": datetime.utcnow().isoformat()
    })
    return {"message": "Session renamed", "title": new_title}


@router.delete("/session/{session_id}")
async def delete_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Delete a session and all its messages"""
    db = firebase_service.get_firestore()
    doc = _sessions_ref(db).document(session_id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Session not found")
    if doc.to_dict()["user_id"] != current_user["uid"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Delete all messages for this session
    msg_docs = _messages_ref(db).where("session_id", "==", session_id).stream()
    for msg in msg_docs:
        msg.reference.delete()

    # Delete session document
    _sessions_ref(db).document(session_id).delete()
    return {"message": "Session deleted"}


# ─────────────────────────────────────────────────────────────
# Messages
# ─────────────────────────────────────────────────────────────

@router.post("/message")
async def send_message(
    payload: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Send a message to a session and get an AI response.
    Loads full history for context before calling the AI.
    """
    session_id = payload.get("session_id")
    user_message = payload.get("message", "").strip()

    if not session_id or not user_message:
        raise HTTPException(status_code=400, detail="session_id and message are required")

    db = firebase_service.get_firestore()

    # Validate session belongs to user
    session_doc = _sessions_ref(db).document(session_id).get()
    if not session_doc.exists:
        raise HTTPException(status_code=404, detail="Session not found")
    session = session_doc.to_dict()
    if session["user_id"] != current_user["uid"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Load existing message history — sort in Python to avoid composite index
    msg_docs = (
        _messages_ref(db)
        .where("session_id", "==", session_id)
        .stream()
    )
    history = sorted(
        [doc.to_dict() for doc in msg_docs],
        key=lambda m: m.get("timestamp", "")
    )

    # Save user message
    user_ts = datetime.utcnow().isoformat()
    _messages_ref(db).add({
        "session_id": session_id,
        "role": "user",
        "message": user_message,
        "timestamp": user_ts,
    })

    # Extract last known tracking ID from history for context
    tracking_id = None
    for msg in reversed(history):
        import re
        match = re.search(r'TRK\d{6}', msg.get("message", ""), re.IGNORECASE)
        if match:
            tracking_id = match.group(0).upper()
            break

    # Also check the current message
    import re
    match = re.search(r'TRK\d{6}', user_message, re.IGNORECASE)
    if match:
        tracking_id = match.group(0).upper()

    # Call chatbot with full history for context
    result = await chatbot_service.process_query(
        query=user_message,
        user_id=current_user["uid"],
        tracking_id=tracking_id,
        history=history
    )

    ai_response = result["response"]

    # Save assistant message
    ai_ts = datetime.utcnow().isoformat()
    _messages_ref(db).add({
        "session_id": session_id,
        "role": "assistant",
        "message": ai_response,
        "timestamp": ai_ts,
    })

    # Update session's updated_at
    _sessions_ref(db).document(session_id).update({"updated_at": ai_ts})

    # Auto-rename session based on first message if still default
    if session.get("title") == "New Chat" and len(history) == 0:
        auto_title = user_message[:40] + ("..." if len(user_message) > 40 else "")
        _sessions_ref(db).document(session_id).update({"title": auto_title})

    return {
        "session_id": session_id,
        "user_message": user_message,
        "ai_response": ai_response,
        "tracking_id": tracking_id,
    }
