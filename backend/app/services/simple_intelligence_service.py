"""
Real Intelligence Service with Ollama LLM Integration

A real intelligence service that uses Ollama for actual LLM responses
instead of static templates. Now answers questions dynamically!
"""

import asyncio
import logging
import re
import json
import httpx
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

class SimpleIntelligenceService:
    """
    Real intelligence service with Ollama LLM integration
    Now provides actual dynamic responses to any question!
    """
    
    def __init__(self):
        self.knowledge_base = self._initialize_knowledge_base()
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        self.client = httpx.AsyncClient(timeout=10.0)  # Reduced from 30s to 10s
        # Simple in-memory cache for responses
        self.response_cache = {}
        self.cache_ttl = 300  # 5 minutes
        logger.info(f"Real Intelligence Service initialized with Ollama model: {self.ollama_model}")
    
    async def _generate_llm_response(self, prompt: str, context: str = "") -> Dict[str, Any]:
        """
        Generate response using Ollama LLM - REAL AI RESPONSES!
        """
        # Check cache first
        cache_key = hashlib.md5(f"{prompt}{context}".encode()).hexdigest()
        if cache_key in self.response_cache:
            cached_response, timestamp = self.response_cache[cache_key]
            # Check if cache is still valid
            if (datetime.utcnow() - timestamp).total_seconds() < self.cache_ttl:
                logger.info("Returning cached response")
                return cached_response

        try:
            # Build the full prompt with context
            system_prompt = """You are Cappy, an intelligent AI assistant with advanced reasoning capabilities. 
You are helpful, knowledgeable, and conversational. Answer questions accurately and engage naturally with users.
Keep responses informative but concise unless asked for details."""
            
            full_prompt = f"{system_prompt}\n\nContext: {context}\n\nUser: {prompt}\n\nCappy:"
            
            # Call Ollama API
            response = await self.client.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": 1000  # Increased from 500 to allow longer responses
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get("response", "").strip()
                
                # Calculate tokens (approximate)
                tokens_used = len(prompt.split()) + len(generated_text.split())

                response_data = {
                    "content": generated_text,
                    "tokens_used": tokens_used,
                    "model": self.ollama_model,
                    "success": True
                }

                # Cache the response
                self.response_cache[cache_key] = (response_data, datetime.utcnow())

                return response_data
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return self._fallback_response(prompt)
                
        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt: str) -> Dict[str, Any]:
        """Fallback when Ollama is not available"""
        return {
            "content": f"I understand you're asking: '{prompt}'. I'm currently having trouble connecting to my AI engine, but I'm designed to provide intelligent responses. Please try again or check if Ollama is running.",
            "tokens_used": len(prompt.split()) + 20,
            "model": "fallback",
            "success": False
        }
    
    def _initialize_knowledge_base(self) -> Dict[str, Any]:
        """Initialize a simple knowledge base for RAG simulation"""
        return {
            "python": {
                "description": "Python is a high-level programming language",
                "topics": ["programming", "data science", "web development", "automation"],
                "relevance": 0.9
            },
            "machine_learning": {
                "description": "Machine learning is a subset of AI that enables computers to learn without explicit programming",
                "topics": ["AI", "algorithms", "data", "models"],
                "relevance": 0.8
            },
            "api": {
                "description": "Application Programming Interface - a set of protocols and tools for building software",
                "topics": ["development", "integration", "web services", "REST"],
                "relevance": 0.7
            },
            "database": {
                "description": "A structured collection of data that can be accessed and managed",
                "topics": ["storage", "SQL", "NoSQL", "data management"],
                "relevance": 0.8
            },
            "cappy": {
                "description": "Cappy is an intelligent AI assistant with advanced reasoning capabilities and multi-database integration",
                "topics": ["AI assistant", "intelligence layer", "chat", "automation"],
                "relevance": 1.0
            }
        }
    
    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: List[Dict[str, Any]] = None,
        attached_files: List[str] = None
    ) -> Dict[str, Any]:
        """
        Process user query through simulated intelligence pipeline
        
        Args:
            query: User's input query
            user_id: User identifier
            conversation_history: Previous conversation messages
            attached_files: List of attached file IDs
            
        Returns:
            Enhanced response with metadata
        """
        start_time = datetime.utcnow()
        
        try:
            # Step 1: Advanced Tokenization and Analysis
            token_analysis = await self._analyze_tokens(query)
            
            # Step 2: Intent Analysis
            intent_analysis = await self._analyze_intent(query)
            
            # Step 3: RAG - Retrieve Relevant Context
            retrieved_context = await self._retrieve_relevant_context(query)
            
            # Step 4: Generate Enhanced Response
            response = await self._generate_intelligent_response(
                query=query,
                token_analysis=token_analysis,
                intent_analysis=intent_analysis,
                retrieved_context=retrieved_context,
                conversation_history=conversation_history or []
            )
            
            # Step 5: Calculate metrics
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return {
                "response": {
                    "content": response["content"],
                    "tokens_used": response["tokens_used"],
                    "model": "cappy-intelligence-v1"
                },
                "metadata": {
                    "processing_time_ms": processing_time,
                    "token_analysis": token_analysis,
                    "intent_analysis": intent_analysis,
                    "rag_sources": retrieved_context["sources"],
                    "context_relevance": retrieved_context["relevance_score"],
                    "enhancement_applied": ["tokenization", "intent_analysis", "rag", "response_optimization"],
                    "confidence": response["confidence"],
                    "user_id": user_id
                }
            }
            
        except Exception as e:
            logger.error(f"Error in intelligence processing: {e}")
            raise
    
    async def _analyze_tokens(self, query: str) -> Dict[str, Any]:
        """
        Simulate advanced tokenization and linguistic analysis
        """
        # Basic tokenization
        tokens = query.lower().split()
        
        # Simulate advanced analysis
        word_count = len(tokens)
        char_count = len(query)
        
        # Extract entities (simple keyword matching)
        entities = []
        for token in tokens:
            if token in self.knowledge_base:
                entities.append({
                    "text": token,
                    "type": "KNOWLEDGE_ENTITY",
                    "confidence": 0.9
                })
        
        # Detect question words
        question_words = ["what", "how", "why", "where", "when", "who", "which"]
        is_question = any(word in tokens for word in question_words) or "?" in query
        
        # Sentiment analysis (simple)
        positive_words = ["good", "great", "excellent", "amazing", "love", "like", "happy"]
        negative_words = ["bad", "terrible", "hate", "dislike", "sad", "angry", "awful"]
        
        positive_count = sum(1 for token in tokens if token in positive_words)
        negative_count = sum(1 for token in tokens if token in negative_words)
        
        sentiment_score = (positive_count - negative_count) / max(len(tokens), 1)
        
        return {
            "word_count": word_count,
            "char_count": char_count,
            "tokens": tokens,
            "entities": entities,
            "is_question": is_question,
            "sentiment_score": sentiment_score,
            "complexity_score": min(word_count / 10.0, 1.0),
            "language": "en"
        }
    
    async def _analyze_intent(self, query: str) -> Dict[str, Any]:
        """
        Analyze user intent from the query with dynamic understanding
        """
        query_lower = query.lower().strip()
        
        # Advanced intent classification with contextual understanding
        
        # Casual check-ins and social interactions
        if any(phrase in query_lower for phrase in ["how's going", "how are you", "what's up", "how's it going", "how you doing"]):
            primary_intent = "social_checkin"
            confidence = 0.95
        elif any(phrase in query_lower for phrase in ["good morning", "good afternoon", "good evening", "have a good day"]):
            primary_intent = "time_based_greeting"
            confidence = 0.9
        elif any(word in query_lower for word in ["hello", "hi", "hey", "greetings", "sup"]):
            primary_intent = "greeting"
            confidence = 0.95
        
        # Questions and inquiries
        elif "?" in query or any(word in query_lower for word in ["what", "how", "why", "where", "when", "who", "which"]):
            if any(word in query_lower for word in ["explain", "tell me", "describe"]):
                primary_intent = "explanation_request"
                confidence = 0.9
            else:
                primary_intent = "question"
                confidence = 0.9
        
        # Requests and commands
        elif any(phrase in query_lower for phrase in ["can you", "could you", "would you", "please help", "i need"]):
            primary_intent = "request"
            confidence = 0.85
        elif any(word in query_lower for word in ["help", "assist", "support"]):
            primary_intent = "help_seeking"
            confidence = 0.85
        
        # Creative and generation tasks
        elif any(word in query_lower for word in ["create", "make", "build", "generate", "write", "design"]):
            primary_intent = "creation"
            confidence = 0.8
        
        # Gratitude and appreciation
        elif any(word in query_lower for word in ["thank", "thanks", "appreciate", "grateful"]):
            primary_intent = "gratitude"
            confidence = 0.9
        
        # Conversational responses
        elif any(phrase in query_lower for phrase in ["i think", "i believe", "in my opinion", "i feel"]):
            primary_intent = "opinion_sharing"
            confidence = 0.8
        elif any(phrase in query_lower for phrase in ["tell me about", "talk about", "discuss"]):
            primary_intent = "topic_exploration"
            confidence = 0.85
        
        # Commands and instructions
        elif query_lower.startswith(("show me", "give me", "find", "search", "look up")):
            primary_intent = "information_retrieval"
            confidence = 0.8
        
        # Conversational fillers and short responses
        elif query_lower in ["ok", "okay", "yes", "no", "sure", "alright", "cool", "nice"]:
            primary_intent = "conversational_response"
            confidence = 0.9
        
        else:
            # Dynamic analysis for general inquiries
            if len(query.split()) <= 3:
                primary_intent = "short_inquiry"
                confidence = 0.7
            else:
                primary_intent = "general_inquiry"
                confidence = 0.6
        
        # Detect topic areas
        topics = []
        for key, knowledge in self.knowledge_base.items():
            if key in query_lower or any(topic in query_lower for topic in knowledge["topics"]):
                topics.append({
                    "topic": key,
                    "confidence": knowledge["relevance"]
                })
        
        return {
            "primary_intent": primary_intent,
            "confidence": confidence,
            "topics": topics,
            "urgency": "normal",  # Could be enhanced
            "complexity": "medium"  # Could be enhanced
        }
    
    async def _retrieve_relevant_context(self, query: str) -> Dict[str, Any]:
        """
        Simulate RAG - Retrieve relevant context from knowledge base
        """
        query_lower = query.lower()
        relevant_sources = []
        total_relevance = 0
        
        # Find relevant knowledge base entries
        for key, knowledge in self.knowledge_base.items():
            relevance_score = 0
            
            # Direct keyword match
            if key in query_lower:
                relevance_score += 0.8
            
            # Topic keyword match
            for topic in knowledge["topics"]:
                if topic in query_lower:
                    relevance_score += 0.3
            
            # Semantic similarity (simplified)
            query_words = set(query_lower.split())
            topic_words = set(" ".join(knowledge["topics"]).split())
            overlap = len(query_words.intersection(topic_words))
            if overlap > 0:
                relevance_score += overlap * 0.1
            
            if relevance_score > 0.1:
                relevant_sources.append({
                    "source": key,
                    "content": knowledge["description"],
                    "relevance": min(relevance_score, 1.0),
                    "topics": knowledge["topics"]
                })
                total_relevance += relevance_score
        
        # Sort by relevance
        relevant_sources.sort(key=lambda x: x["relevance"], reverse=True)
        
        return {
            "sources": relevant_sources[:3],  # Top 3 most relevant
            "relevance_score": min(total_relevance / 3.0, 1.0),
            "context_used": len(relevant_sources) > 0
        }
    
    async def _generate_intelligent_response(
        self,
        query: str,
        token_analysis: Dict[str, Any],
        intent_analysis: Dict[str, Any],
        retrieved_context: Dict[str, Any],
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate REAL intelligent response using Ollama LLM
        """
        # Build context from RAG sources
        context_text = ""
        relevant_sources = retrieved_context["sources"]
        
        if relevant_sources:
            context_parts = []
            for source in relevant_sources[:2]:  # Top 2 most relevant
                context_parts.append(f"- {source['content']}")
            context_text = "Relevant information:\n" + "\n".join(context_parts)
        
        # Add conversation history context
        if conversation_history:
            history_text = "\nRecent conversation:\n"
            for msg in conversation_history[-3:]:  # Last 3 messages
                role = msg.get("role", "unknown")
                content = msg.get("content", "")[:100]  # Truncate long messages
                history_text += f"{role}: {content}\n"
            context_text = context_text + history_text if context_text else history_text
        
        # Generate response using REAL LLM
        llm_response = await self._generate_llm_response(query, context_text)
        
        # Calculate confidence based on LLM success and context availability
        confidence = self._calculate_response_confidence(
            intent_analysis["confidence"],
            retrieved_context["relevance_score"],
            len(relevant_sources)
        )
        
        # If LLM failed, adjust confidence
        if not llm_response.get("success", True):
            confidence *= 0.5
        
        return {
            "content": llm_response["content"],
            "tokens_used": llm_response["tokens_used"],
            "confidence": confidence
        }
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.client.aclose()
    
    def _calculate_response_confidence(
        self,
        intent_confidence: float,
        context_relevance: float,
        source_count: int
    ) -> float:
        """Calculate overall response confidence"""
        base_confidence = intent_confidence * 0.4
        context_confidence = context_relevance * 0.4
        source_confidence = min(source_count / 3.0, 1.0) * 0.2
        
        return min(base_confidence + context_confidence + source_confidence, 1.0)
    
    async def process_file(
        self,
        file_path: str,
        file_type: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Process uploaded files (simplified version)
        """
        try:
            # Simulate file processing
            file_size = len(file_path)  # Simplified
            
            return {
                "success": True,
                "message": f"File processed successfully. Type: {file_type}, simulated content extraction completed.",
                "file_type": file_type,
                "processed_size": file_size,
                "extracted_entities": ["sample_entity"],
                "processing_method": "simplified_intelligence"
            }
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of intelligence service and Ollama connection"""
        ollama_status = "disconnected"
        
        try:
            # Test Ollama connection
            response = await self.client.get(f"{self.ollama_base_url}/api/tags")
            if response.status_code == 200:
                ollama_status = "connected"
        except:
            ollama_status = "disconnected"
        
        return {
            "status": "healthy" if ollama_status == "connected" else "degraded",
            "service_type": "real_llm_intelligence",
            "ollama_status": ollama_status,
            "ollama_model": self.ollama_model,
            "knowledge_base_size": len(self.knowledge_base),
            "capabilities": [
                "real_llm_responses",
                "tokenization", 
                "intent_analysis",
                "rag_integration",
                "dynamic_question_answering",
                "conversation_history",
                "file_processing"
            ],
            "timestamp": datetime.utcnow().isoformat()
        }