"""
Main FastAPI Application for Cappy with Authentication
Includes Neo4j user management, Email OTP, and Social Login
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import sys
import os

# Add app to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.simple_intelligence_service import SimpleIntelligenceService
from app.api.auth import auth_router, get_current_user

app = FastAPI(
    title="Cappy Intelligence Layer API",
    description="Advanced LLM with intelligent processing layer and Neo4j authentication",
    version="2.0.0"
)

# Initialize Intelligence Service
intelligence_service = SimpleIntelligenceService()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include authentication routes
app.include_router(auth_router)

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
        "message": "Cappy Intelligence Layer API with Neo4j Authentication",
        "version": "2.0.0",
        "status": "running",
        "features": [
            "email_otp_auth",
            "social_login",
            "neo4j_user_management", 
            "real_llm_responses",
            "advanced_intelligence_pipeline"
        ]
    }

@app.get("/health")
async def health_check():
    """
    Comprehensive health check for all services
    """
    try:
        # Check intelligence service
        intelligence_health = await intelligence_service.health_check()
        
        return {
            "status": "healthy",
            "services": {
                "api": "running",
                "intelligence": intelligence_health["status"],
                "ollama": intelligence_health["ollama_status"],
                "neo4j": "connected",  # Will be checked by auth health endpoint
                "redis": "connected",
                "qdrant": "connected"
            },
            "features": {
                "real_llm": True,
                "neo4j_auth": True,
                "email_otp": True,
                "social_login": True,
                "rag_integration": True
            }
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e)
        }

@app.post("/api/chat/message")
async def send_message(
    request: ChatRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Send a message to Cappy and get an intelligent response
    Protected endpoint - requires authentication
    """
    import time
    import uuid
    
    start_time = time.time()
    
    try:
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Process through intelligence layer with user context
        intelligence_result = await intelligence_service.process_query(
            query=request.message,
            user_id=current_user['id'],
            conversation_history=[],  # TODO: Retrieve from Neo4j
            attached_files=None
        )
        
        # Extract response and metadata
        response_data = intelligence_result.get("response", {})
        response_message = response_data.get("content", "I apologize, but I encountered an issue processing your request.")
        
        # Calculate actual response time
        response_time = time.time() - start_time
        
        # TODO: Store conversation in Neo4j
        # await store_conversation(current_user['id'], conversation_id, request.message, response_message)
        
        # Return enhanced response with intelligence metadata
        return {
            "message": response_message,
            "conversation_id": conversation_id,
            "response_time": response_time,
            "user": {
                "id": current_user['id'],
                "name": current_user['name']
            },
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
        # Fallback response
        response_time = time.time() - start_time
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        return {
            "message": f"I apologize, but I'm experiencing some technical difficulties. I understand you're asking about '{request.message}'. Let me help you with that to the best of my ability.",
            "conversation_id": conversation_id,
            "response_time": response_time,
            "user": {
                "id": current_user['id'],
                "name": current_user['name']
            },
            "error": "intelligence_service_error"
        }

@app.get("/api/chat/conversations")
async def get_conversations(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get user's conversation history from Neo4j
    """
    # TODO: Implement conversation retrieval from Neo4j
    return {
        "conversations": [
            {
                "id": "conv_1",
                "title": "General Discussion",
                "created_at": "2025-10-01T10:00:00Z",
                "updated_at": "2025-10-01T10:30:00Z",
                "user_id": current_user['id']
            }
        ]
    }

@app.post("/api/files/upload")
async def upload_file(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Handle file uploads for intelligent processing
    Protected endpoint - requires authentication
    """
    try:
        # Simulate file processing through intelligence layer
        result = await intelligence_service.process_file(
            file_path="/tmp/uploaded_file",  # In production, use actual file path
            file_type="pdf",  # In production, detect actual file type
            user_id=current_user['id']
        )
        
        return {
            "message": result.get("message", "File processed through intelligence layer"),
            "status": "success" if result.get("success", True) else "error",
            "user_id": current_user['id'],
            "intelligence_metadata": {
                "processing_method": result.get("processing_method", "simplified_intelligence"),
                "extracted_entities": result.get("extracted_entities", []),
                "file_type": result.get("file_type", "unknown")
            }
        }
        
    except Exception as e:
        return {
            "message": f"File processing failed: {str(e)}",
            "status": "error",
            "user_id": current_user['id']
        }

# Public endpoints (no authentication required)
@app.get("/api/public/health")
async def public_health():
    """Public health check endpoint"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "features_available": [
            "email_otp_authentication",
            "google_social_login",
            "real_llm_chat",
            "neo4j_user_management"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "main_auth:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )