"""
Main Intelligence Orchestrator
Coordinates all ML/DL processing components
"""

import asyncio
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import torch
from datetime import datetime
import httpx
import os

from .models.embedding_engine import EmbeddingEngine
from .config import config

# Import retriever (will fail gracefully if Qdrant not available)
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from rag.simple_retriever import SimpleRetriever
    RETRIEVER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Retriever not available: {e}")
    RETRIEVER_AVAILABLE = False

# Import monitoring and caching
from utils.monitoring import metrics
from utils.cache import SimpleCache


@dataclass
class QueryResult:
    """Container for query processing result"""
    response: str
    intent: str = "general"
    entities: List[Dict[str, Any]] = field(default_factory=list)
    sources: List[Dict[str, Any]] = field(default_factory=list)
    tokens_used: int = 0
    confidence: float = 0.0
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class IntelligenceOrchestrator:
    """
    Main orchestrator coordinating all intelligence layer components.
    Manages the complete pipeline from query to response.
    """

    def __init__(self, custom_config: Optional[Dict[str, Any]] = None):
        """
        Initialize intelligence orchestrator.

        Args:
            custom_config: Optional custom configuration override
        """
        self.config = custom_config or config

        print("🚀 Initializing Cappy Intelligence Layer...")

        # Initialize embedding engine
        embedding_config = self.config['models']['embedding']
        self.embedding_engine = None  # Will be lazy-loaded
        self.embedding_model_name = embedding_config['name']
        self.embedding_device = embedding_config['device']

        # Initialize retriever
        try:
            if RETRIEVER_AVAILABLE:
                self.retriever = SimpleRetriever(self.config)
            else:
                self.retriever = None
        except Exception as e:
            print(f"⚠️ Retriever initialization failed: {e}")
            self.retriever = None

        # Initialize cache
        self.cache = SimpleCache(
            default_ttl=self.config['databases']['redis']['default_ttl']
        )

        # Initialize Ollama client
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        self.http_client = httpx.AsyncClient(timeout=30.0)

        # Statistics
        self.query_count = 0
        self.total_tokens = 0

        print(f"✅ Intelligence Layer initialized (Ollama: {self.ollama_model})")

    async def _ensure_models_loaded(self):
        """Lazy load models on first use"""
        if self.embedding_engine is None:
            self.embedding_engine = EmbeddingEngine(
                self.embedding_model_name,
                self.embedding_device
            )

    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        max_tokens: Optional[int] = None
    ) -> QueryResult:
        """Process a user query through the intelligence pipeline."""
        start_time = time.time()

        # Check cache
        cache_key = self.cache._generate_key(query, user_id)
        cached = self.cache.get(cache_key)
        if cached:
            print("✅ Cache hit!")
            return cached

        # Ensure models are loaded
        await self._ensure_models_loaded()

        try:
            # Stage 1: Generate query embedding
            query_embedding = await self.embedding_engine.encode_queries(query)

            # Stage 2: Retrieve context
            retrieved_docs = await self._retrieve_context(query, query_embedding)

            # Stage 3: Build response
            response = await self._generate_response(
                query,
                retrieved_docs,
                conversation_history
            )

            # Stage 4: Calculate metrics
            processing_time = time.time() - start_time
            tokens_used = self._estimate_tokens(query, response)

            # Create result
            result = QueryResult(
                response=response,
                intent="general",
                entities=[],
                sources=[
                    {
                        'content': doc['content'][:200] + "...",
                        'score': doc['score']
                    }
                    for doc in retrieved_docs[:5]
                ],
                tokens_used=tokens_used,
                confidence=0.75,
                processing_time=processing_time,
                metadata={
                    'query_number': self.query_count + 1,
                    'total_docs_retrieved': len(retrieved_docs),
                    'cache_hit': False
                }
            )

            # Update statistics
            self.query_count += 1
            self.total_tokens += tokens_used
            metrics.record_query(user_id, tokens_used, processing_time)

            # Cache result
            self.cache.set(cache_key, result, ttl=3600)

            return result

        except Exception as e:
            print(f"❌ Error processing query: {e}")
            metrics.record_error()
            raise

    async def _retrieve_context(
        self,
        query: str,
        query_embedding: torch.Tensor
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context using RAG.
        """
        if self.retriever is None:
            return []

        try:
            # Retrieve documents
            rag_config = self.config['rag']
            top_k = rag_config['retrieval_top_k']

            documents = await self.retriever.retrieve(
                query_embedding=query_embedding,
                top_k=top_k
            )

            # Convert to dict format
            return [
                {
                    'content': doc.content,
                    'score': doc.score,
                    'metadata': doc.metadata
                }
                for doc in documents
            ]

        except Exception as e:
            print(f"❌ Context retrieval error: {e}")
            return []

    async def _generate_response(
        self,
        query: str,
        context: List[Dict[str, Any]],
        history: Optional[List[Dict[str, Any]]]
    ) -> str:
        """
        Generate response using Ollama LLM with RAG context.
        """
        try:
            # Build system prompt
            system_prompt = """You are Cappy, an intelligent AI assistant with advanced reasoning capabilities.
You are helpful, knowledgeable, and conversational. Answer questions accurately and engage naturally with users.
Keep responses informative but concise unless asked for details."""

            # Build context from retrieved documents
            context_text = ""
            if context and len(context) > 0:
                context_parts = []
                for doc in context[:3]:  # Top 3 most relevant
                    content = doc.get('content', '')
                    score = doc.get('score', 0)
                    if content:
                        context_parts.append(f"- {content} (relevance: {score:.2f})")

                if context_parts:
                    context_text = "\n\nRelevant information from knowledge base:\n" + "\n".join(context_parts)

            # Build conversation history
            history_text = ""
            if history and len(history) > 0:
                history_text = "\n\nRecent conversation:\n"
                for msg in history[-3:]:  # Last 3 messages
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")[:150]
                    history_text += f"{role}: {content}\n"

            # Build full prompt
            full_prompt = f"{system_prompt}{context_text}{history_text}\n\nUser: {query}\n\nCappy:"

            # Call Ollama API
            response = await self.http_client.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "max_tokens": 500
                    }
                }
            )

            if response.status_code == 200:
                result = response.json()
                generated_text = result.get("response", "").strip()
                return generated_text
            else:
                print(f"⚠️ Ollama API error: {response.status_code}")
                return self._fallback_response(query, context)

        except Exception as e:
            print(f"❌ Error calling Ollama: {e}")
            return self._fallback_response(query, context)

    def _fallback_response(self, query: str, context: List[Dict[str, Any]]) -> str:
        """Fallback response when Ollama is unavailable"""
        if context and len(context) > 0:
            # Use retrieved context
            top_doc = context[0].get('content', '')
            return f"Based on available information: {top_doc}\n\n(Note: Ollama LLM is currently unavailable, showing retrieved context only)"
        else:
            return f"I understand your query: '{query}'. However, I'm currently having trouble connecting to my AI engine. Please ensure Ollama is running at {self.ollama_base_url}"

    def _estimate_tokens(self, query: str, response: str) -> int:
        """Estimate token count"""
        # Simple estimation: ~0.75 tokens per word
        text = query + " " + response
        words = len(text.split())
        return int(words * 0.75)

    async def get_statistics(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        return {
            'total_queries': self.query_count,
            'total_tokens_used': self.total_tokens,
            'avg_tokens_per_query': (
                self.total_tokens / self.query_count if self.query_count > 0 else 0
            ),
            'models_loaded': {
                'embedding': self.embedding_engine is not None
            }
        }

    async def shutdown(self):
        """Graceful shutdown"""
        print("🛑 Shutting down Intelligence Layer...")
        # Cleanup resources
        await self.http_client.aclose()
        print("✅ Shutdown complete")
