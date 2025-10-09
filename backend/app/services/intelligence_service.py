"""
Intelligence Service

Bridge between the API layer and the Intelligence Layer.
Handles orchestration of AI/ML processing for chat interactions.
"""

import sys
import os
import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

# Add intelligence layer to Python path
intelligence_layer_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'intelligence-layer')
sys.path.append(intelligence_layer_path)

from intelligence_layer import IntelligenceLayer
from app.core.config import settings

logger = logging.getLogger(__name__)

class IntelligenceService:
    """
    Service layer for AI/ML intelligence processing
    """
    
    def __init__(self):
        self.intelligence_layer = None
        self._initialize_intelligence_layer()
    
    def _initialize_intelligence_layer(self):
        """Initialize the intelligence layer"""
        try:
            self.intelligence_layer = IntelligenceLayer()
            logger.info("Intelligence Layer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Intelligence Layer: {e}")
            # In production, you might want to fall back to a simpler service
            self.intelligence_layer = None
    
    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: List[Dict[str, Any]] = None,
        attached_files: List[str] = None
    ) -> Dict[str, Any]:
        """
        Process user query through intelligence layer
        
        Args:
            query: User's input query
            user_id: User identifier
            conversation_history: Previous conversation messages
            attached_files: List of attached file IDs
            
        Returns:
            Enhanced response with metadata
        """
        try:
            if self.intelligence_layer:
                # Use the full intelligence layer
                result = await self.intelligence_layer.process_query(
                    query=query,
                    user_id=user_id,
                    conversation_history=conversation_history or [],
                    attached_files=attached_files or []
                )
                return result
            else:
                # Fallback to simple processing
                return await self._fallback_processing(query, user_id)
                
        except Exception as e:
            logger.error(f"Error in intelligence service: {e}")
            return await self._fallback_processing(query, user_id)
    
    async def _fallback_processing(
        self, 
        query: str, 
        user_id: str
    ) -> Dict[str, Any]:
        """
        Fallback processing when intelligence layer is not available
        """
        # Simple response generation (in production, call OpenAI or other LLM)
        response_content = self._generate_simple_response(query)
        tokens_used = len(query.split()) + len(response_content.split())
        
        return {
            "response": {
                "content": response_content,
                "tokens_used": tokens_used,
                "model": "fallback"
            },
            "metadata": {
                "processing_time_ms": 100,
                "method": "fallback",
                "confidence": 0.7,
                "enhancement_applied": False
            }
        }
    
    def _generate_simple_response(self, query: str) -> str:
        """
        Generate a simple response (placeholder for actual LLM call)
        """
        # In production, this would call OpenAI, Anthropic, or your LLM
        if "?" in query:
            return f"That's an interesting question about {query[:50]}. Let me help you with that..."
        elif any(word in query.lower() for word in ["help", "assist", "support"]):
            return "I'm here to help! What specific assistance do you need?"
        elif any(word in query.lower() for word in ["hello", "hi", "hey"]):
            return "Hello! I'm Cappy, your intelligent AI assistant. How can I help you today?"
        else:
            return f"Thank you for your message. I understand you're asking about {query[:50]}{'...' if len(query) > 50 else ''}. Let me provide you with a helpful response."
    
    async def process_file(
        self,
        file_path: str,
        file_type: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Process uploaded files through intelligence layer
        
        Args:
            file_path: Path to uploaded file
            file_type: Type of file (pdf, docx, image, etc.)
            user_id: User identifier
            
        Returns:
            File processing results
        """
        try:
            if self.intelligence_layer:
                result = await self.intelligence_layer.process_file(
                    file_path=file_path,
                    file_type=file_type,
                    user_id=user_id
                )
                return result
            else:
                # Fallback file processing
                return {
                    "success": True,
                    "message": "File received but full processing unavailable",
                    "file_type": file_type
                }
                
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_conversation_insights(
        self,
        conversation_id: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Get AI-powered insights about a conversation
        
        Args:
            conversation_id: Conversation identifier
            user_id: User identifier
            
        Returns:
            Conversation insights and analytics
        """
        try:
            if self.intelligence_layer:
                insights = await self.intelligence_layer.get_conversation_insights(
                    conversation_id=conversation_id,
                    user_id=user_id
                )
                return insights
            else:
                # Fallback insights
                return {
                    "message_count": 0,
                    "avg_response_time": 2.5,
                    "dominant_topics": ["general"],
                    "sentiment_progression": [0.5],
                    "complexity_score": 0.5,
                    "user_engagement": 0.7,
                    "note": "Limited insights available"
                }
                
        except Exception as e:
            logger.error(f"Error getting conversation insights: {e}")
            return {"error": str(e)}
    
    async def optimize_response(
        self,
        response: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Optimize response for better user experience
        
        Args:
            response: Original response text
            context: Conversation context
            
        Returns:
            Optimized response
        """
        try:
            if self.intelligence_layer and hasattr(self.intelligence_layer, 'response_optimizer'):
                optimized = await self.intelligence_layer.response_optimizer.optimize(
                    response={"content": response},
                    context=context
                )
                return optimized.get("content", response)
            else:
                # Simple optimization
                return self._simple_response_optimization(response)
                
        except Exception as e:
            logger.error(f"Error optimizing response: {e}")
            return response
    
    def _simple_response_optimization(self, response: str) -> str:
        """
        Simple response optimization without AI
        """
        # Basic optimizations
        optimized = response.strip()
        
        # Remove excessive whitespace
        import re
        optimized = re.sub(r'\s+', ' ', optimized)
        
        # Ensure proper capitalization
        if optimized and not optimized[0].isupper():
            optimized = optimized[0].upper() + optimized[1:]
        
        # Ensure proper ending punctuation
        if optimized and optimized[-1] not in '.!?':
            optimized += '.'
        
        return optimized
    
    async def analyze_user_intent(
        self,
        query: str,
        conversation_history: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze user intent from query
        
        Args:
            query: User's query
            conversation_history: Previous conversation
            
        Returns:
            Intent analysis results
        """
        try:
            if self.intelligence_layer and hasattr(self.intelligence_layer, 'tokenizer'):
                analysis = await self.intelligence_layer.tokenizer.analyze(query)
                return analysis.get("intent_analysis", {})
            else:
                # Simple intent detection
                return self._simple_intent_detection(query)
                
        except Exception as e:
            logger.error(f"Error analyzing intent: {e}")
            return {"primary_intent": "general", "confidence": 0.5}
    
    def _simple_intent_detection(self, query: str) -> Dict[str, Any]:
        """
        Simple intent detection without AI
        """
        query_lower = query.lower()
        
        if "?" in query:
            return {"primary_intent": "question", "confidence": 0.8}
        elif any(word in query_lower for word in ["please", "can you", "could you"]):
            return {"primary_intent": "request", "confidence": 0.7}
        elif any(word in query_lower for word in ["help", "assist", "support"]):
            return {"primary_intent": "help", "confidence": 0.8}
        elif any(word in query_lower for word in ["hello", "hi", "hey"]):
            return {"primary_intent": "greeting", "confidence": 0.9}
        else:
            return {"primary_intent": "general", "confidence": 0.6}
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of intelligence service
        """
        return {
            "status": "healthy" if self.intelligence_layer else "fallback",
            "intelligence_layer_available": self.intelligence_layer is not None,
            "service_mode": "full" if self.intelligence_layer else "fallback",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_service_status(self) -> Dict[str, Any]:
        """
        Get status of intelligence service components
        """
        return {
            "intelligence_layer_available": self.intelligence_layer is not None,
            "service_mode": "full" if self.intelligence_layer else "fallback",
            "timestamp": datetime.utcnow().isoformat()
        }