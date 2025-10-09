from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import logging
import uuid
from datetime import datetime

from app.core.database import get_db, get_redis
from app.services.intelligence_service import IntelligenceService
from app.schemas.chat import SendMessageRequest, SendMessageResponse, MessageResponse

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize intelligence service
intelligence_service = IntelligenceService()

class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket
    
    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
    
    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)
    
    async def send_typing_indicator(self, user_id: str, is_typing: bool):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_json({
                "type": "typing",
                "is_typing": is_typing
            })

manager = ConnectionManager()

@router.post("/message", response_model=SendMessageResponse)
async def send_message(
    request: SendMessageRequest,
    db = Depends(get_db)
):
    """
    Send a message to Cappy and get an intelligent response
    """
    try:
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Process with intelligence layer
        intelligence_result = await intelligence_service.process_query(
            query=request.message,
            user_id="demo_user",  # Simplified for now
            conversation_history=[],  # Simplified for now
            attached_files=request.attachments or []
        )
        
        # Extract response and metadata
        response_content = intelligence_result.get("response", {}).get("content", "I'm sorry, I couldn't process your request.")
        tokens_used = intelligence_result.get("response", {}).get("tokens_used", 0)
        metadata = intelligence_result.get("metadata", {})
        
        # Create message response
        message_response = MessageResponse(
            id=str(uuid.uuid4()),
            role="assistant",
            content=response_content,
            timestamp=datetime.utcnow(),
            tokens=tokens_used,
            metadata=metadata
        )
        
        return SendMessageResponse(
            message=message_response,
            tokensUsed=tokens_used,
            conversationId=conversation_id
        )
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket endpoint for real-time chat
    """
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            
            if data.get("type") == "message":
                # Send typing indicator
                await manager.send_typing_indicator(user_id, True)
                
                # Process message (similar to HTTP endpoint)
                # This is a simplified version - in production, you'd want to
                # reuse the same logic as the HTTP endpoint
                message = data.get("message", "")
                
                # Simulate processing delay
                await asyncio.sleep(1)
                
                # Send response
                response = {
                    "type": "message",
                    "content": f"Response to: {message}",
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await manager.send_typing_indicator(user_id, False)
                await websocket.send_json(response)
            
            elif data.get("type") == "typing":
                # Handle typing indicators from client
                pass
                
    except WebSocketDisconnect:
        manager.disconnect(user_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(user_id)

@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db = Depends(get_db)
):
    """
    Get messages for a specific conversation
    """
    # Verify conversation belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.timestamp.asc()).all()
    
    return [
        MessageResponse(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            timestamp=msg.timestamp,
            tokens=msg.token_count,
            metadata=msg.metadata
        )
        for msg in messages
    ]

@router.get("/conversations/{conversation_id}/insights")
async def get_conversation_insights(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db = Depends(get_db)
):
    """
    Get AI-powered insights about a conversation
    """
    # Verify conversation belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    try:
        insights = await intelligence_service.get_conversation_insights(
            conversation_id=conversation_id,
            user_id=current_user.id
        )
        return insights
    except Exception as e:
        logger.error(f"Error getting conversation insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate insights")

@router.post("/conversations/{conversation_id}/regenerate")
async def regenerate_response(
    conversation_id: str,
    message_id: str,
    current_user: User = Depends(get_current_user),
    db = Depends(get_db)
):
    """
    Regenerate the last assistant response
    """
    # Verify conversation and message belong to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    message = db.query(Message).filter(
        Message.id == message_id,
        Message.conversation_id == conversation_id,
        Message.role == "assistant"
    ).first()
    
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    # Get the user message that prompted this response
    user_message = db.query(Message).filter(
        Message.conversation_id == conversation_id,
        Message.timestamp < message.timestamp,
        Message.role == "user"
    ).order_by(Message.timestamp.desc()).first()
    
    if not user_message:
        raise HTTPException(status_code=400, detail="Cannot find original user message")
    
    try:
        # Get conversation history up to the user message
        conversation_history = db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.timestamp <= user_message.timestamp
        ).order_by(Message.timestamp.asc()).all()
        
        history_dict = [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in conversation_history
        ]
        
        # Process with intelligence layer
        intelligence_result = await intelligence_service.process_query(
            query=user_message.content,
            user_id=current_user.id,
            conversation_history=history_dict[:-1]  # Exclude the user message itself
        )
        
        # Update the existing message
        new_content = intelligence_result.get("response", {}).get("content", "I'm sorry, I couldn't regenerate the response.")
        new_tokens = intelligence_result.get("response", {}).get("tokens_used", 0)
        new_metadata = intelligence_result.get("metadata", {})
        
        message.content = new_content
        message.token_count = new_tokens
        message.metadata = new_metadata
        message.timestamp = datetime.utcnow()  # Update timestamp
        
        db.commit()
        
        return MessageResponse(
            id=message.id,
            role="assistant",
            content=new_content,
            timestamp=message.timestamp,
            tokens=new_tokens,
            metadata=new_metadata
        )
        
    except Exception as e:
        logger.error(f"Error regenerating response: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to regenerate response")