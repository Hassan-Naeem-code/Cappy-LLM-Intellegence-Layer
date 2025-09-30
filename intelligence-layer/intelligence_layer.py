"""
Cappy Intelligence Layer

This module contains the core AI/ML intelligence layer that enhances
traditional LLM responses through advanced processing techniques.
"""

from typing import List, Dict, Any, Optional, Tuple
import asyncio
import logging
from datetime import datetime

import torch
import numpy as np
from transformers import AutoTokenizer, AutoModel
from sentence_transformers import SentenceTransformer
import spacy
from sklearn.metrics.pairwise import cosine_similarity

from .context_manager import ContextManager
from .rag_engine import RAGEngine
from .neural_enhancer import NeuralEnhancer
from .response_optimizer import ResponseOptimizer
from .tokenization import AdvancedTokenizer
from ..core.config import settings

logger = logging.getLogger(__name__)

class IntelligenceLayer:
    """
    Main Intelligence Layer that orchestrates all AI/ML components
    to enhance LLM responses through advanced processing.
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Intelligence Layer initialized on device: {self.device}")
        
        # Initialize components
        self.tokenizer = AdvancedTokenizer()
        self.context_manager = ContextManager()
        self.rag_engine = RAGEngine()
        self.neural_enhancer = NeuralEnhancer()
        self.response_optimizer = ResponseOptimizer()
        
        # Load models
        self._load_models()
        
    def _load_models(self):
        """Load and initialize all ML models"""
        try:
            # Sentence transformer for embeddings
            self.embedding_model = SentenceTransformer(
                settings.EMBEDDING_MODEL,
                device=self.device
            )
            
            # SpaCy for NLP processing
            self.nlp = spacy.load("en_core_web_sm")
            
            logger.info("All models loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load models: {e}")
            raise
    
    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: List[Dict[str, Any]] = None,
        attached_files: List[str] = None
    ) -> Dict[str, Any]:
        """
        Main processing pipeline for user queries.
        
        Args:
            query: User's input query
            user_id: User identifier
            conversation_history: Previous messages in conversation
            attached_files: List of file IDs attached to the query
            
        Returns:
            Enhanced response with metadata
        """
        start_time = datetime.utcnow()
        
        try:
            # Step 1: Advanced Tokenization and Analysis
            token_analysis = await self.tokenizer.analyze(query)
            
            # Step 2: Context Understanding and Management
            context = await self.context_manager.build_context(
                query=query,
                user_id=user_id,
                conversation_history=conversation_history,
                attached_files=attached_files,
                token_analysis=token_analysis
            )
            
            # Step 3: RAG - Retrieve Relevant Information
            retrieved_context = await self.rag_engine.retrieve_context(
                query=query,
                user_context=context,
                embedding=self._get_query_embedding(query)
            )
            
            # Step 4: Neural Enhancement
            enhanced_input = await self.neural_enhancer.enhance_input(
                query=query,
                context=context,
                retrieved_context=retrieved_context
            )
            
            # Step 5: Generate Base Response (would call your LLM here)
            base_response = await self._generate_base_response(enhanced_input)
            
            # Step 6: Response Optimization
            optimized_response = await self.response_optimizer.optimize(
                response=base_response,
                query=query,
                context=context,
                user_id=user_id
            )
            
            # Calculate processing metrics
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return {
                "response": optimized_response,
                "metadata": {
                    "processing_time_ms": processing_time,
                    "token_analysis": token_analysis,
                    "context_relevance": context.get("relevance_score", 0),
                    "rag_sources": retrieved_context.get("sources", []),
                    "enhancement_applied": enhanced_input.get("enhancements", []),
                    "optimization_score": optimized_response.get("optimization_score", 0),
                    "confidence": optimized_response.get("confidence", 0),
                    "model_used": settings.CHAT_MODEL,
                    "device": str(self.device)
                }
            }
            
        except Exception as e:
            logger.error(f"Error in intelligence layer processing: {e}")
            raise
    
    def _get_query_embedding(self, query: str) -> np.ndarray:
        """Generate embedding for the query"""
        return self.embedding_model.encode([query])[0]
    
    async def _generate_base_response(self, enhanced_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate base response using LLM (placeholder for actual LLM call)
        In production, this would call OpenAI, Anthropic, or your custom LLM
        """
        # This is a placeholder - in production you'd call your actual LLM
        prompt = enhanced_input.get("enhanced_prompt", enhanced_input.get("query", ""))
        
        # Simulate LLM call (replace with actual LLM integration)
        response = {
            "content": f"Enhanced response to: {prompt}",
            "tokens_used": len(prompt.split()) * 2,  # Rough estimate
            "model": settings.CHAT_MODEL
        }
        
        return response
    
    async def process_file(
        self,
        file_path: str,
        file_type: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Process uploaded files for better understanding
        
        Args:
            file_path: Path to the uploaded file
            file_type: Type of file (pdf, docx, image, etc.)
            user_id: User identifier
            
        Returns:
            Processing results and extracted information
        """
        try:
            # Extract content based on file type
            if file_type in ["pdf", "docx", "txt"]:
                content = await self._extract_text_content(file_path, file_type)
            elif file_type in ["jpg", "jpeg", "png", "gif"]:
                content = await self._extract_image_content(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Generate embeddings for the content
            if content:
                embeddings = self.embedding_model.encode([content])[0]
                
                # Store in vector database
                await self.rag_engine.store_document(
                    content=content,
                    embeddings=embeddings,
                    metadata={
                        "user_id": user_id,
                        "file_path": file_path,
                        "file_type": file_type,
                        "processed_at": datetime.utcnow().isoformat()
                    }
                )
                
                return {
                    "success": True,
                    "content_length": len(content),
                    "embeddings_generated": True,
                    "file_type": file_type
                }
            else:
                return {
                    "success": False,
                    "error": "No content extracted from file"
                }
                
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _extract_text_content(self, file_path: str, file_type: str) -> str:
        """Extract text content from documents"""
        if file_type == "pdf":
            # Use PyPDF2 or similar
            import PyPDF2
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                return text
        elif file_type == "docx":
            # Use python-docx
            from docx import Document
            doc = Document(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        elif file_type == "txt":
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        else:
            raise ValueError(f"Unsupported text file type: {file_type}")
    
    async def _extract_image_content(self, file_path: str) -> str:
        """Extract content from images (OCR, image description, etc.)"""
        # Placeholder for image processing
        # In production, you'd use OCR (Tesseract) or vision models
        return f"Image content from {file_path}"
    
    async def get_conversation_insights(
        self,
        conversation_id: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Analyze conversation patterns and provide insights
        """
        try:
            conversation_data = await self.context_manager.get_conversation_context(
                conversation_id, user_id
            )
            
            if not conversation_data:
                return {"error": "Conversation not found"}
            
            messages = conversation_data.get("messages", [])
            
            # Analyze conversation patterns
            insights = {
                "message_count": len(messages),
                "avg_response_time": self._calculate_avg_response_time(messages),
                "dominant_topics": await self._extract_topics(messages),
                "sentiment_progression": await self._analyze_sentiment_progression(messages),
                "complexity_score": self._calculate_complexity_score(messages),
                "user_engagement": self._calculate_engagement_score(messages)
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Error analyzing conversation {conversation_id}: {e}")
            return {"error": str(e)}
    
    def _calculate_avg_response_time(self, messages: List[Dict]) -> float:
        """Calculate average response time in the conversation"""
        # Placeholder implementation
        return 2.5  # seconds
    
    async def _extract_topics(self, messages: List[Dict]) -> List[str]:
        """Extract dominant topics from conversation"""
        # Use NLP to extract topics
        all_text = " ".join([msg.get("content", "") for msg in messages])
        doc = self.nlp(all_text)
        
        # Extract key entities and topics
        topics = list(set([ent.label_ for ent in doc.ents]))
        return topics[:5]  # Top 5 topics
    
    async def _analyze_sentiment_progression(self, messages: List[Dict]) -> List[float]:
        """Analyze how sentiment changes throughout the conversation"""
        # Placeholder for sentiment analysis
        return [0.5, 0.6, 0.7, 0.8]  # Positive progression
    
    def _calculate_complexity_score(self, messages: List[Dict]) -> float:
        """Calculate complexity score of the conversation"""
        # Analyze linguistic complexity
        total_words = sum(len(msg.get("content", "").split()) for msg in messages)
        avg_words_per_message = total_words / len(messages) if messages else 0
        
        # Simple complexity metric based on average message length
        return min(avg_words_per_message / 20.0, 1.0)
    
    def _calculate_engagement_score(self, messages: List[Dict]) -> float:
        """Calculate user engagement score"""
        if not messages:
            return 0.0
        
        user_messages = [msg for msg in messages if msg.get("role") == "user"]
        engagement = len(user_messages) / len(messages)
        
        return engagement