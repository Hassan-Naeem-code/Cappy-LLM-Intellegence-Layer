"""
RAG (Retrieval Augmented Generation) Engine

This module implements advanced RAG capabilities for contextual information
retrieval and semantic search across documents and conversation history.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from datetime import datetime
import json

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

class RAGEngine:
    """
    Advanced RAG engine for intelligent information retrieval
    """
    
    def __init__(self, qdrant_url: str = "http://localhost:6333"):
        self.qdrant_client = QdrantClient(url=qdrant_url)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.collections = {
            "documents": "documents",
            "conversations": "conversations",
            "knowledge_base": "knowledge_base"
        }
        
    async def retrieve_context(
        self,
        query: str,
        user_context: Dict[str, Any],
        embedding: np.ndarray,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Retrieve relevant context for the query using semantic search
        
        Args:
            query: User's query
            user_context: Context about the user and conversation
            embedding: Query embedding vector
            top_k: Number of top results to retrieve
            similarity_threshold: Minimum similarity score
            
        Returns:
            Retrieved context with sources and relevance scores
        """
        try:
            # Search across different collections
            document_results = await self._search_documents(
                embedding, user_context.get("user_id"), top_k
            )
            
            conversation_results = await self._search_conversations(
                embedding, user_context.get("user_id"), top_k
            )
            
            knowledge_results = await self._search_knowledge_base(
                embedding, top_k
            )
            
            # Combine and rank results
            all_results = []
            all_results.extend(self._format_results(document_results, "document"))
            all_results.extend(self._format_results(conversation_results, "conversation"))
            all_results.extend(self._format_results(knowledge_results, "knowledge"))
            
            # Filter by similarity threshold and sort by relevance
            filtered_results = [
                result for result in all_results 
                if result["similarity"] >= similarity_threshold
            ]
            filtered_results.sort(key=lambda x: x["similarity"], reverse=True)
            
            # Select diverse results (avoid too many from same source)
            diverse_results = self._select_diverse_results(filtered_results, top_k)
            
            # Build context summary
            context_summary = self._build_context_summary(diverse_results, query)
            
            return {
                "context": context_summary,
                "sources": diverse_results,
                "total_sources": len(all_results),
                "filtered_count": len(filtered_results),
                "retrieval_method": "semantic_search",
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in RAG retrieval: {e}")
            return {
                "context": "",
                "sources": [],
                "error": str(e)
            }
    
    async def _search_documents(
        self, 
        embedding: np.ndarray, 
        user_id: str, 
        top_k: int
    ) -> List[Any]:
        """Search in user's documents"""
        try:
            results = self.qdrant_client.search(
                collection_name=self.collections["documents"],
                query_vector=embedding.tolist(),
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="user_id",
                            match=MatchValue(value=user_id)
                        )
                    ]
                ),
                limit=top_k,
                with_payload=True
            )
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return []
    
    async def _search_conversations(
        self, 
        embedding: np.ndarray, 
        user_id: str, 
        top_k: int
    ) -> List[Any]:
        """Search in conversation history"""
        try:
            results = self.qdrant_client.search(
                collection_name=self.collections["conversations"],
                query_vector=embedding.tolist(),
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="user_id",
                            match=MatchValue(value=user_id)
                        )
                    ]
                ),
                limit=top_k,
                with_payload=True
            )
            return results
        except Exception as e:
            logger.error(f"Error searching conversations: {e}")
            return []
    
    async def _search_knowledge_base(
        self, 
        embedding: np.ndarray, 
        top_k: int
    ) -> List[Any]:
        """Search in general knowledge base"""
        try:
            results = self.qdrant_client.search(
                collection_name=self.collections["knowledge_base"],
                query_vector=embedding.tolist(),
                limit=top_k,
                with_payload=True
            )
            return results
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []
    
    def _format_results(self, results: List[Any], source_type: str) -> List[Dict[str, Any]]:
        """Format search results into consistent structure"""
        formatted = []
        
        for result in results:
            try:
                formatted.append({
                    "id": result.id,
                    "content": result.payload.get("content", ""),
                    "title": result.payload.get("title", ""),
                    "source_type": source_type,
                    "similarity": result.score,
                    "metadata": result.payload.get("metadata", {}),
                    "timestamp": result.payload.get("timestamp", ""),
                    "url": result.payload.get("url", "")
                })
            except Exception as e:
                logger.error(f"Error formatting result: {e}")
                continue
                
        return formatted
    
    def _select_diverse_results(
        self, 
        results: List[Dict[str, Any]], 
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Select diverse results to avoid redundancy"""
        if len(results) <= top_k:
            return results
        
        selected = []
        source_counts = {}
        
        for result in results:
            source_type = result["source_type"]
            
            # Limit results per source type
            max_per_source = max(1, top_k // 3)
            if source_counts.get(source_type, 0) < max_per_source:
                selected.append(result)
                source_counts[source_type] = source_counts.get(source_type, 0) + 1
                
                if len(selected) >= top_k:
                    break
        
        return selected
    
    def _build_context_summary(
        self, 
        results: List[Dict[str, Any]], 
        query: str
    ) -> str:
        """Build a coherent context summary from retrieved results"""
        if not results:
            return ""
        
        # Group results by source type
        grouped = {}
        for result in results:
            source_type = result["source_type"]
            if source_type not in grouped:
                grouped[source_type] = []
            grouped[source_type].append(result)
        
        # Build summary sections
        summary_parts = []
        
        if "document" in grouped:
            doc_content = " ".join([r["content"][:200] + "..." for r in grouped["document"]])
            summary_parts.append(f"From your documents: {doc_content}")
        
        if "conversation" in grouped:
            conv_content = " ".join([r["content"][:150] + "..." for r in grouped["conversation"]])
            summary_parts.append(f"From previous conversations: {conv_content}")
        
        if "knowledge" in grouped:
            kb_content = " ".join([r["content"][:200] + "..." for r in grouped["knowledge"]])
            summary_parts.append(f"From knowledge base: {kb_content}")
        
        return " | ".join(summary_parts)
    
    async def store_document(
        self,
        content: str,
        embeddings: np.ndarray,
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Store a document in the vector database
        
        Args:
            content: Document content
            embeddings: Document embeddings
            metadata: Document metadata including user_id, file_path, etc.
            
        Returns:
            Success status
        """
        try:
            point = PointStruct(
                id=metadata.get("id", str(hash(content))),
                vector=embeddings.tolist(),
                payload={
                    "content": content,
                    "title": metadata.get("title", ""),
                    "user_id": metadata.get("user_id"),
                    "file_path": metadata.get("file_path", ""),
                    "file_type": metadata.get("file_type", ""),
                    "timestamp": metadata.get("processed_at", datetime.utcnow().isoformat()),
                    "metadata": metadata
                }
            )
            
            self.qdrant_client.upsert(
                collection_name=self.collections["documents"],
                points=[point]
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing document: {e}")
            return False
    
    async def store_conversation(
        self,
        conversation_id: str,
        messages: List[Dict[str, Any]],
        user_id: str
    ) -> bool:
        """
        Store conversation history for retrieval
        
        Args:
            conversation_id: Unique conversation identifier
            messages: List of messages in the conversation
            user_id: User identifier
            
        Returns:
            Success status
        """
        try:
            # Combine messages into context chunks
            chunks = self._create_conversation_chunks(messages)
            
            points = []
            for i, chunk in enumerate(chunks):
                embedding = self.embedding_model.encode([chunk["content"]])[0]
                
                point = PointStruct(
                    id=f"{conversation_id}_{i}",
                    vector=embedding.tolist(),
                    payload={
                        "content": chunk["content"],
                        "conversation_id": conversation_id,
                        "user_id": user_id,
                        "message_count": chunk["message_count"],
                        "timestamp": chunk["timestamp"],
                        "title": f"Conversation chunk {i+1}"
                    }
                )
                points.append(point)
            
            if points:
                self.qdrant_client.upsert(
                    collection_name=self.collections["conversations"],
                    points=points
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing conversation: {e}")
            return False
    
    def _create_conversation_chunks(
        self, 
        messages: List[Dict[str, Any]], 
        chunk_size: int = 5
    ) -> List[Dict[str, Any]]:
        """Create meaningful chunks from conversation messages"""
        chunks = []
        
        for i in range(0, len(messages), chunk_size):
            chunk_messages = messages[i:i + chunk_size]
            
            # Combine messages in the chunk
            content_parts = []
            for msg in chunk_messages:
                role = msg.get("role", "")
                content = msg.get("content", "")
                content_parts.append(f"{role}: {content}")
            
            chunk = {
                "content": " | ".join(content_parts),
                "message_count": len(chunk_messages),
                "timestamp": chunk_messages[-1].get("timestamp", ""),
                "start_message": i,
                "end_message": min(i + chunk_size - 1, len(messages) - 1)
            }
            
            chunks.append(chunk)
        
        return chunks
    
    async def update_knowledge_base(
        self,
        knowledge_items: List[Dict[str, Any]]
    ) -> int:
        """
        Update the general knowledge base
        
        Args:
            knowledge_items: List of knowledge items to add/update
            
        Returns:
            Number of items successfully added
        """
        try:
            points = []
            success_count = 0
            
            for item in knowledge_items:
                try:
                    content = item.get("content", "")
                    if not content:
                        continue
                    
                    embedding = self.embedding_model.encode([content])[0]
                    
                    point = PointStruct(
                        id=item.get("id", str(hash(content))),
                        vector=embedding.tolist(),
                        payload={
                            "content": content,
                            "title": item.get("title", ""),
                            "category": item.get("category", "general"),
                            "source": item.get("source", ""),
                            "url": item.get("url", ""),
                            "timestamp": item.get("timestamp", datetime.utcnow().isoformat()),
                            "metadata": item.get("metadata", {})
                        }
                    )
                    
                    points.append(point)
                    success_count += 1
                    
                except Exception as e:
                    logger.error(f"Error processing knowledge item: {e}")
                    continue
            
            if points:
                self.qdrant_client.upsert(
                    collection_name=self.collections["knowledge_base"],
                    points=points
                )
            
            return success_count
            
        except Exception as e:
            logger.error(f"Error updating knowledge base: {e}")
            return 0
    
    async def search_similar_conversations(
        self,
        query: str,
        user_id: str,
        exclude_conversation_id: str = None,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Find similar conversations for context
        
        Args:
            query: Current query
            user_id: User identifier
            exclude_conversation_id: Conversation to exclude from results
            top_k: Number of results to return
            
        Returns:
            List of similar conversations
        """
        try:
            query_embedding = self.embedding_model.encode([query])[0]
            
            # Build filter conditions
            filter_conditions = [
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            ]
            
            if exclude_conversation_id:
                filter_conditions.append(
                    FieldCondition(
                        key="conversation_id",
                        match=MatchValue(value=exclude_conversation_id)
                    )
                )
            
            results = self.qdrant_client.search(
                collection_name=self.collections["conversations"],
                query_vector=query_embedding.tolist(),
                query_filter=Filter(must=filter_conditions),
                limit=top_k,
                with_payload=True
            )
            
            return self._format_results(results, "conversation")
            
        except Exception as e:
            logger.error(f"Error searching similar conversations: {e}")
            return []