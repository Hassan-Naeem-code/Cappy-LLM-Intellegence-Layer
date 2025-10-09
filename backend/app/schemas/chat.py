from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class SendMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    attachments: Optional[List[str]] = []

class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    timestamp: datetime
    tokens: Optional[int] = 0
    metadata: Optional[Dict[str, Any]] = {}

class SendMessageResponse(BaseModel):
    message: MessageResponse
    tokensUsed: int
    conversationId: str

class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    total_tokens: int

class TokenUsageResponse(BaseModel):
    used: int
    limit: int
    reset_at: datetime
    percentage: float

class ChatInsightsResponse(BaseModel):
    message_count: int
    avg_response_time: float
    dominant_topics: List[str]
    sentiment_progression: List[float]
    complexity_score: float
    user_engagement: float

class Conversation(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int
    last_message: Optional[str] = None

class ConversationCreate(BaseModel):
    title: Optional[str] = None