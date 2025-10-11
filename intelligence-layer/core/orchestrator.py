"""
Main Intelligence Orchestrator
Coordinates all ML/DL processing components
"""

import asyncio
import os
# Import Neural Enhancement Layer v2 (ACTIVE NEURAL PROCESSING)
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
import torch

from .config import config
from .models.embedding_engine import EmbeddingEngine
from .processors.context_processor import ContextProcessor
# Import new intelligence layer components
from .processors.token_optimizer import TokenOptimizer

sys.path.insert(0, str(Path(__file__).parent.parent))
from neural_enhancer_v2 import NeuralEnhancer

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

# Import ML components
from ml.feature_engineering import FeatureEngineer
from ml.model_registry import ModelRegistry
# Import pipeline
from pipelines.query_pipeline import QueryPipeline
from utils.redis_cache import RedisCache
# Import monitoring and caching
from utils.monitoring import metrics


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
        embedding_config = self.config["models"]["embedding"]
        self.embedding_engine = None  # Will be lazy-loaded
        self.embedding_model_name = embedding_config["name"]
        self.embedding_device = embedding_config["device"]

        # Initialize retriever
        try:
            if RETRIEVER_AVAILABLE:
                self.retriever = SimpleRetriever(self.config)
            else:
                self.retriever = None
        except Exception as e:
            print(f"⚠️ Retriever initialization failed: {e}")
            self.retriever = None

        # Initialize Redis cache (distributed)
        redis_config = self.config["databases"]["redis"]
        self.cache = RedisCache(
            host=os.getenv("REDIS_HOST", redis_config["host"]),
            port=redis_config["port"],
            db=redis_config["db"],
            default_ttl=redis_config["default_ttl"]
        )

        # Initialize new intelligence components
        self.token_optimizer = TokenOptimizer(self.config)
        self.context_processor = ContextProcessor(self.config)
        self.feature_engineer = FeatureEngineer()
        self.model_registry = ModelRegistry("models/registry.json")

        # Lazy-load embedding engine for neural enhancer (will be set in _ensure_models_loaded)
        self.neural_enhancer = None
        self.neural_active = False

        # Initialize query pipeline
        try:
            self.pipeline = QueryPipeline(self.config)
            self.use_pipeline = True
        except Exception as e:
            print(f"⚠️ Pipeline initialization failed, using legacy mode: {e}")
            self.pipeline = None
            self.use_pipeline = False

        # Initialize Ollama client
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        self.http_client = httpx.AsyncClient(timeout=30.0)

        # Statistics and token tracking
        self.query_count = 0
        self.total_tokens = 0
        self.user_token_usage = {}  # Track per-user token usage

        print(f"✅ Intelligence Layer initialized (Ollama: {self.ollama_model})")
        print(f"   Pipeline mode: {'Enabled' if self.use_pipeline else 'Legacy'}")

    async def _ensure_models_loaded(self):
        """Lazy load models on first use"""
        if self.embedding_engine is None:
            try:
                self.embedding_engine = EmbeddingEngine(
                    self.embedding_model_name, self.embedding_device
                )
                print("✅ Embedding engine loaded")
            except Exception as e:
                print(f"❌ Failed to load embedding engine: {e}")
                raise Exception(f"Embedding engine initialization failed: {e}")

        # Initialize Neural Enhancement Layer v2 with embedding engine
        if self.neural_enhancer is None:
            try:
                self.neural_enhancer = NeuralEnhancer(
                    self.config, self.embedding_engine
                )
                self.neural_active = True
                print(
                    "   🧠 Neural Enhancement Layer v2: ACTIVE (with real embeddings)"
                )
            except Exception as e:
                print(f"⚠️ Neural enhancer initialization failed: {e}")
                self.neural_enhancer = None
                self.neural_active = False
                print("   🧠 Neural Enhancement Layer v2: DISABLED (using fallback)")

    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        max_tokens: Optional[int] = None,
    ) -> QueryResult:
        """Process a user query through the intelligence pipeline."""
        start_time = time.time()

        # Check cache
        cache_key = self.cache._generate_key(query, user_id)
        cached = self.cache.get(cache_key)
        if cached:
            print("✅ Cache hit!")
            return cached

        # Check token budget for user
        user_usage = self._get_user_token_usage(user_id)
        daily_limit = self.config.get("tokens", {}).get("daily_limit", 1000)

        if user_usage >= daily_limit:
            raise Exception(
                f"Daily token limit ({daily_limit}) exceeded for user {user_id}"
            )

        # Ensure models are loaded
        await self._ensure_models_loaded()

        try:
            # Use pipeline mode if available
            if self.use_pipeline:
                result = await self._process_with_pipeline(
                    query, user_id, conversation_history
                )
            else:
                result = await self._process_legacy(
                    query, user_id, conversation_history
                )

            # Update token tracking
            tokens_used = result.tokens_used
            self._update_user_tokens(user_id, tokens_used)
            self.query_count += 1
            self.total_tokens += tokens_used
            metrics.record_query(user_id, tokens_used, result.processing_time)

            # Cache result
            self.cache.set(cache_key, result, ttl=3600)

            return result

        except Exception as e:
            print(f"❌ Error processing query: {e}")
            metrics.record_error()
            raise

    async def _process_with_pipeline(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]],
    ) -> QueryResult:
        """Process query using new pipeline"""
        start_time = time.time()

        # Generate query embedding for pipeline
        query_embedding = None
        try:
            query_embedding = await self.embedding_engine.encode_queries(query)
            # Ensure it's a tensor (handle single query case)
            if (
                hasattr(query_embedding, "dim")
                and query_embedding.dim() == 2
                and query_embedding.size(0) == 1
            ):
                query_embedding = query_embedding.squeeze(0)
        except Exception as e:
            print(f"❌ Pipeline embedding generation failed: {e}")

        # Execute pipeline
        pipeline_results = await self.pipeline.execute(
            query=query,
            context={
                "user_id": user_id,
                "conversation_history": conversation_history or [],
                "retrieval_k": self.config["rag"]["retrieval_top_k"],
                "query_embedding": query_embedding,  # Add embedding to context
            },
            components={
                "retriever": self.retriever,
                "context_processor": self.context_processor,
                "llm": self._create_llm_component(),
            },
        )

        # Extract results
        final_response = (
            pipeline_results["stage_results"]
            .get("post_processing", {})
            .get("final_response", "")
        )
        generated = pipeline_results["stage_results"].get("response_generation", {})
        built_context = pipeline_results.get("context", {}).get("built_context")

        processing_time = time.time() - start_time
        tokens_used = self.token_optimizer.count_tokens(query + " " + final_response)

        return QueryResult(
            response=final_response,
            intent="general",
            entities=[],
            sources=(
                built_context.sources
                if built_context and hasattr(built_context, "sources")
                else []
            ),
            tokens_used=tokens_used,
            confidence=generated.get("confidence", 0.75),
            processing_time=processing_time,
            metadata={
                "query_number": self.query_count + 1,
                "pipeline_mode": True,
                "stages_completed": pipeline_results.get("stages_completed", []),
                "cache_hit": False,
            },
        )

    async def _process_legacy(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]],
    ) -> QueryResult:
        """Legacy processing (original implementation)"""
        start_time = time.time()

        # Stage 1: Generate query embedding
        try:
            query_embedding = await self.embedding_engine.encode_queries(query)

            # Ensure it's a tensor (handle single query case)
            if (
                hasattr(query_embedding, "dim")
                and query_embedding.dim() == 2
                and query_embedding.size(0) == 1
            ):
                query_embedding = query_embedding.squeeze(0)

        except Exception as e:
            print(f"❌ Embedding generation failed: {e}")
            # Skip retrieval if embedding fails
            retrieved_docs = []
            query_embedding = None

        # Stage 2: Retrieve context
        if query_embedding is not None:
            retrieved_docs = await self._retrieve_context(query, query_embedding)
        else:
            retrieved_docs = []

        # Stage 3: Build context with new context processor
        processed_context = await self.context_processor.build_context(
            query=query,
            retrieved_docs=retrieved_docs,
            conversation_history=conversation_history or [],
            entities=[],
        )

        # Stage 4: Optimize context for token budget
        remaining_tokens = self.config["tokens"][
            "daily_limit"
        ] - self._get_user_token_usage(user_id)
        optimized_context = self.token_optimizer.optimize_context(
            query=query,
            context=processed_context.text,
            max_tokens=min(remaining_tokens, 500),
        )

        # Stage 5: Build response
        response = await self._generate_response_with_context(
            query, optimized_context, conversation_history
        )

        # Stage 6: Calculate metrics
        processing_time = time.time() - start_time
        tokens_used = self.token_optimizer.count_tokens(query + " " + response)

        # Create result
        result = QueryResult(
            response=response,
            intent="general",
            entities=[],
            sources=processed_context.sources,
            tokens_used=tokens_used,
            confidence=0.75,
            processing_time=processing_time,
            metadata={
                "query_number": self.query_count + 1,
                "total_docs_retrieved": len(retrieved_docs),
                "context_optimized": len(processed_context.text)
                > len(optimized_context),
                "cache_hit": False,
            },
        )

        return result

    def _create_llm_component(self):
        """Create LLM component wrapper for pipeline"""

        class LLMComponent:
            def __init__(self, orchestrator):
                self.orchestrator = orchestrator

            async def generate(self, query: str, context: str) -> Dict[str, Any]:
                response = await self.orchestrator._generate_response_with_context(
                    query, context, []
                )
                return {
                    "text": response,
                    "confidence": 0.75,
                    "tokens_used": self.orchestrator.token_optimizer.count_tokens(
                        response
                    ),
                }

        return LLMComponent(self)

    def _get_user_token_usage(self, user_id: str) -> int:
        """Get current token usage for user today"""
        # Simple implementation - in production, this should check database/cache
        return self.user_token_usage.get(user_id, 0)

    def _update_user_tokens(self, user_id: str, tokens: int):
        """Update user token usage"""
        if user_id not in self.user_token_usage:
            self.user_token_usage[user_id] = 0
        self.user_token_usage[user_id] += tokens

    async def _retrieve_context(
        self, query: str, query_embedding: torch.Tensor
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context using RAG.
        """
        if self.retriever is None:
            return []

        try:
            # Validate embedding is actually a tensor
            if not hasattr(query_embedding, "cpu"):
                print(
                    f"❌ Invalid embedding type - expected tensor, got {type(query_embedding)}"
                )
                return []

            # Retrieve documents
            rag_config = self.config["rag"]
            top_k = rag_config["retrieval_top_k"]

            documents = await self.retriever.retrieve(
                query_embedding=query_embedding, top_k=top_k
            )

            # Convert to dict format
            return [
                {"content": doc.content, "score": doc.score, "metadata": doc.metadata}
                for doc in documents
            ]

        except Exception as e:
            print(f"❌ Context retrieval error: {e}")
            return []

    async def _generate_response_with_context(
        self, query: str, context_text: str, history: Optional[List[Dict[str, Any]]]
    ) -> str:
        """
        Generate response using Ollama LLM with optimized context string.
        """
        try:
            # Build system prompt
            system_prompt = """You are Cappy, an intelligent AI assistant with advanced reasoning capabilities.
You are helpful, knowledgeable, and conversational. Answer questions accurately and engage naturally with users.
Keep responses informative but concise unless asked for details."""

            # Build conversation history
            history_text = ""
            if history and len(history) > 0:
                history_text = "\n\nRecent conversation:\n"
                for msg in history[-3:]:  # Last 3 messages
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")[:150]
                    history_text += f"{role}: {content}\n"

            # Build full prompt
            context_section = (
                f"\n\nRelevant context:\n{context_text}" if context_text else ""
            )
            full_prompt = f"{system_prompt}{context_section}{history_text}\n\nUser: {query}\n\nCappy:"

            # Call Ollama API with optimized settings
            response = await self.http_client.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": 256,  # Reduced from 500 for faster responses
                        "num_ctx": 2048,     # Context window
                    },
                },
                timeout=15.0  # Increased timeout for reliability
            )

            if response.status_code == 200:
                result = response.json()
                generated_text = result.get("response", "").strip()
                return generated_text
            else:
                print(f"⚠️ Ollama API error: {response.status_code}")
                return self._fallback_response(query, [])

        except Exception as e:
            print(f"❌ Error calling Ollama: {e}")
            return self._fallback_response(query, [])

    async def _generate_response(
        self,
        query: str,
        context: List[Dict[str, Any]],
        history: Optional[List[Dict[str, Any]]],
    ) -> str:
        """
        Generate response using Ollama LLM with RAG context (legacy method).
        """
        # Convert context list to text
        context_text = ""
        if context and len(context) > 0:
            context_parts = []
            for doc in context[:3]:  # Top 3 most relevant
                content = doc.get("content", "")
                score = doc.get("score", 0)
                if content:
                    context_parts.append(f"- {content} (relevance: {score:.2f})")
            if context_parts:
                context_text = "\n".join(context_parts)

        return await self._generate_response_with_context(query, context_text, history)

    def _fallback_response(self, query: str, context: List[Dict[str, Any]]) -> str:
        """Fallback response when Ollama is unavailable"""
        if context and len(context) > 0:
            # Use retrieved context
            top_doc = context[0].get("content", "")
            return f"Based on available information: {top_doc}\n\n(Note: Ollama LLM is currently unavailable, showing retrieved context only)"
        else:
            return f"I understand your query: '{query}'. However, I'm currently having trouble connecting to my AI engine. Please ensure Ollama is running at {self.ollama_base_url}"

    def _estimate_tokens(self, query: str, response: str) -> int:
        """Estimate token count using token optimizer"""
        text = query + " " + response
        return self.token_optimizer.count_tokens(text)

    async def get_statistics(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        return {
            "total_queries": self.query_count,
            "total_tokens_used": self.total_tokens,
            "avg_tokens_per_query": (
                self.total_tokens / self.query_count if self.query_count > 0 else 0
            ),
            "models_loaded": {"embedding": self.embedding_engine is not None},
            "pipeline_enabled": self.use_pipeline,
            "components_loaded": {
                "token_optimizer": True,
                "context_processor": True,
                "feature_engineer": True,
                "model_registry": True,
                "pipeline": self.use_pipeline,
            },
        }

    def get_user_token_stats(self, user_id: str) -> Dict[str, Any]:
        """Get detailed token statistics for a user"""
        usage = self._get_user_token_usage(user_id)
        daily_limit = self.config.get("tokens", {}).get("daily_limit", 1000)

        return self.token_optimizer.calculate_daily_usage(
            user_id=user_id, usage_history=[{"tokens": usage}]
        )

    async def shutdown(self):
        """Graceful shutdown"""
        print("🛑 Shutting down Intelligence Layer...")
        # Cleanup resources
        await self.http_client.aclose()
        print("✅ Shutdown complete")
