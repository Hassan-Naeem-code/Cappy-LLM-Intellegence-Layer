"""
FastAPI Backend with Intelligence Layer Integration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import sys
from pathlib import Path

# Add intelligence layer to path
sys.path.insert(0, str(Path(__file__).parent.parent / "intelligence-layer"))

from core.orchestrator import IntelligenceOrchestrator

# Create FastAPI app
app = FastAPI(
    title="Cappy Backend API",
    description="Backend API with Intelligence Layer",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize intelligence layer
orchestrator = None


@app.on_event("startup")
async def startup():
    """Initialize on startup"""
    global orchestrator
    orchestrator = IntelligenceOrchestrator()
    print("✅ Backend started with Intelligence Layer")


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    if orchestrator:
        await orchestrator.shutdown()


# Request/Response Models
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    user_id: str
    conversation_history: Optional[List[Dict[str, Any]]] = None
    max_tokens: Optional[int] = Field(None, ge=100, le=2000)


class QueryResponse(BaseModel):
    response: str
    intent: str
    entities: List[Dict[str, Any]]
    sources: List[Dict[str, Any]]
    tokens_used: int
    confidence: float
    processing_time: float
    metadata: Dict[str, Any]


# Routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Cappy Backend",
        "status": "operational",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}


@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process query through intelligence layer
    """
    try:
        result = await orchestrator.process_query(
            query=request.query,
            user_id=request.user_id,
            conversation_history=request.conversation_history,
            max_tokens=request.max_tokens
        )

        return QueryResponse(
            response=result.response,
            intent=result.intent,
            entities=result.entities,
            sources=result.sources,
            tokens_used=result.tokens_used,
            confidence=result.confidence,
            processing_time=result.processing_time,
            metadata=result.metadata
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get intelligence layer statistics"""
    try:
        stats = await orchestrator.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
