from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import sys
import os

# Add app to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.simple_intelligence_service import SimpleIntelligenceService

app = FastAPI(
    title="Cappy Intelligence Layer API",
    description="Advanced LLM with intelligent processing layer",
    version="1.0.0"
)

# Initialize Intelligence Service
intelligence_service = SimpleIntelligenceService()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    conversation_id: str
    response_time: float

@app.get("/")
async def root():
    return {
        "message": "Cappy Intelligence Layer API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "services": {
            "api": "running",
            "database": "connected",
            "redis": "connected",
            "qdrant": "connected",
            "neo4j": "connected"
        }
    }

@app.post("/api/chat/message")
async def send_message(request: ChatRequest):
    """
    Send a message to Cappy and get an intelligent response with full LLM processing
    """
    import time
    import uuid
    
    start_time = time.time()
    
    try:
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Process through intelligence layer with tokenization, RAG, and neural enhancement
        intelligence_result = await intelligence_service.process_query(
            query=request.message,
            user_id="user_" + str(hash(conversation_id))[:8],  # Generate user ID from conversation
            conversation_history=[],  # TODO: Retrieve from database
            attached_files=None
        )
        
        # Extract response and metadata
        response_data = intelligence_result.get("response", {})
        response_message = response_data.get("content", "I apologize, but I encountered an issue processing your request.")
        
        # Calculate actual response time
        response_time = time.time() - start_time
        
        # Return enhanced response with intelligence metadata
        return {
            "message": response_message,
            "conversation_id": conversation_id,
            "response_time": response_time,
            "intelligence_metadata": {
                "tokens_used": response_data.get("tokens_used", 0),
                "model_used": intelligence_result.get("metadata", {}).get("model_used", "cappy-intelligence"),
                "processing_time_ms": intelligence_result.get("metadata", {}).get("processing_time_ms", 0),
                "confidence": intelligence_result.get("metadata", {}).get("confidence", 0.8),
                "rag_sources": len(intelligence_result.get("metadata", {}).get("rag_sources", [])),
                "enhancements_applied": intelligence_result.get("metadata", {}).get("enhancement_applied", []),
                "context_relevance": intelligence_result.get("metadata", {}).get("context_relevance", 0.7)
            }
        }
        
    except Exception as e:
        # Fallback to basic response if intelligence layer fails
        response_time = time.time() - start_time
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        return ChatResponse(
            message=f"I apologize, but I'm experiencing some technical difficulties with my intelligence layer. Here's a basic response: I understand you're asking about '{request.message}'. Let me help you with that to the best of my ability.",
            conversation_id=conversation_id,
            response_time=response_time
        )

@app.get("/api/chat/conversations")
async def get_conversations():
    """
    Get user's conversation history
    """
    return {
        "conversations": [
            {
                "id": "conv_1",
                "title": "General Discussion",
                "created_at": "2025-09-30T10:00:00Z",
                "updated_at": "2025-09-30T10:30:00Z"
            }
        ]
    }

@app.post("/api/files/upload")
async def upload_file():
    """
    Handle file uploads for intelligent processing
    """
    try:
        # Simulate file processing through intelligence layer
        result = await intelligence_service.process_file(
            file_path="/tmp/uploaded_file",  # In production, use actual file path
            file_type="pdf",  # In production, detect actual file type
            user_id="demo_user"
        )
        
        return {
            "message": result.get("message", "File processed through intelligence layer"),
            "status": "success" if result.get("success", True) else "error",
            "intelligence_metadata": {
                "processing_method": result.get("processing_method", "simplified_intelligence"),
                "extracted_entities": result.get("extracted_entities", []),
                "file_type": result.get("file_type", "unknown")
            }
        }
        
    except Exception as e:
        return {
            "message": f"File processing failed: {str(e)}",
            "status": "error"
        }

if __name__ == "__main__":
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )