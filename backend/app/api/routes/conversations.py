from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.schemas.chat import Conversation, ConversationCreate

router = APIRouter()

@router.get("/", response_model=List[Conversation])
async def get_conversations(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get user conversations"""
    # Mock conversations for now
    conversations = [
        {
            "id": "conv_1",
            "title": "Python Development Help",
            "created_at": "2025-09-30T09:00:00Z",
            "updated_at": "2025-09-30T10:30:00Z",
            "message_count": 15,
            "last_message": "Thanks for explaining the FastAPI concepts!"
        },
        {
            "id": "conv_2", 
            "title": "Machine Learning Discussion",
            "created_at": "2025-09-29T14:00:00Z",
            "updated_at": "2025-09-29T16:45:00Z",
            "message_count": 8,
            "last_message": "Can you help me understand neural networks?"
        },
        {
            "id": "conv_3",
            "title": "General Chat",
            "created_at": "2025-09-28T11:00:00Z",
            "updated_at": "2025-09-28T11:30:00Z",
            "message_count": 3,
            "last_message": "Hello Cappy!"
        }
    ]
    return conversations[skip:skip + limit]

@router.post("/", response_model=Conversation)
async def create_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation"""
    return {
        "id": "conv_new",
        "title": conversation.title or "New Conversation",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "message_count": 0,
        "last_message": None
    }

@router.get("/{conversation_id}", response_model=Conversation)
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific conversation"""
    if conversation_id == "conv_1":
        return {
            "id": "conv_1",
            "title": "Python Development Help",
            "created_at": "2025-09-30T09:00:00Z",
            "updated_at": "2025-09-30T10:30:00Z",
            "message_count": 15,
            "last_message": "Thanks for explaining the FastAPI concepts!"
        }
    else:
        raise HTTPException(status_code=404, detail="Conversation not found")

@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Delete a conversation"""
    return {"message": f"Conversation {conversation_id} deleted successfully"}

@router.put("/{conversation_id}/title")
async def update_conversation_title(
    conversation_id: str,
    title: str,
    db: Session = Depends(get_db)
):
    """Update conversation title"""
    return {"message": f"Conversation title updated to: {title}"}