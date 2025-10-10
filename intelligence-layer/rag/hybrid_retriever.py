"""
Hybrid Retrieval System

Combines semantic search (embeddings) with keyword search (BM25) and reranking
for improved retrieval accuracy.

Author: Cappy Intelligence Layer
Version: 1.0
"""

import logging
import math
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch

logger = logging.getLogger(__name__)


@dataclass
class RetrievalResult:
    """Container for retrieval results"""

    content: str
    score: float
    metadata: Dict[str, Any]
    source: str  # 'semantic', 'keyword', or 'hybrid'
    rank: int


class BM25Retriever:
    """BM25 keyword-based retrieval"""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """
        Initialize BM25 retriever.

        Args:
            k1: Term frequency saturation parameter
            b: Length normalization parameter
        """
        self.k1 = k1
        self.b = b
        self.documents = []
        self.doc_lengths = []
        self.avg_doc_length = 0.0
        self.doc_freqs = {}
        self.idf = {}
        self.num_docs = 0

        logger.info(f"BM25Retriever initialized (k1={k1}, b={b})")

    def index_documents(self, documents: List[Dict[str, Any]]):
        """
        Index documents for BM25 search.

        Args:
            documents: List of documents with 'content' field
        """
        logger.info(f"Indexing {len(documents)} documents for BM25...")

        self.documents = documents
        self.num_docs = len(documents)

        # Tokenize and compute document lengths
        tokenized_docs = []
        for doc in documents:
            content = doc.get("content", "")
            tokens = self._tokenize(content)
            tokenized_docs.append(tokens)
            self.doc_lengths.append(len(tokens))

        self.avg_doc_length = (
            sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        )

        # Compute document frequencies
        for tokens in tokenized_docs:
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.doc_freqs[token] = self.doc_freqs.get(token, 0) + 1

        # Compute IDF
        for token, df in self.doc_freqs.items():
            self.idf[token] = math.log((self.num_docs - df + 0.5) / (df + 0.5) + 1.0)

        logger.info(f"BM25 index built: {len(self.idf)} unique terms")

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Search documents using BM25.

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of ranked documents with scores
        """
        if not self.documents:
            return []

        query_tokens = self._tokenize(query)
        scores = []

        for idx, doc in enumerate(self.documents):
            doc_tokens = self._tokenize(doc.get("content", ""))
            score = self._calculate_bm25_score(query_tokens, doc_tokens, idx)
            scores.append((idx, score))

        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)

        # Return top-k with scores
        results = []
        for rank, (idx, score) in enumerate(scores[:top_k]):
            results.append(
                {
                    "content": self.documents[idx].get("content", ""),
                    "score": float(score),
                    "metadata": self.documents[idx].get("metadata", {}),
                    "source": "keyword",
                    "rank": rank,
                }
            )

        return results

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        # Lowercase and split on whitespace/punctuation
        import re

        text = text.lower()
        tokens = re.findall(r"\w+", text)
        return tokens

    def _calculate_bm25_score(
        self, query_tokens: List[str], doc_tokens: List[str], doc_idx: int
    ) -> float:
        """
        Calculate BM25 score for a document.

        Args:
            query_tokens: Tokenized query
            doc_tokens: Tokenized document
            doc_idx: Document index

        Returns:
            BM25 score
        """
        score = 0.0
        doc_length = self.doc_lengths[doc_idx]
        doc_term_freqs = Counter(doc_tokens)

        for term in query_tokens:
            if term not in self.idf:
                continue

            tf = doc_term_freqs.get(term, 0)
            idf = self.idf[term]

            # BM25 formula
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (
                1 - self.b + self.b * (doc_length / self.avg_doc_length)
            )

            score += idf * (numerator / denominator)

        return score


class CrossEncoderReranker:
    """Cross-encoder based reranking (simplified version)"""

    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize reranker.

        Args:
            model_name: Optional cross-encoder model name
        """
        self.model_name = model_name
        logger.info(
            "CrossEncoderReranker initialized (using similarity-based reranking)"
        )

    async def rerank(
        self, query: str, candidates: List[Dict[str, Any]], top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Rerank candidates using cross-encoder or similarity.

        Args:
            query: Original query
            candidates: Candidate documents
            top_k: Number of results to return

        Returns:
            Reranked list of documents
        """
        if not candidates:
            return []

        # Simple reranking based on query-document similarity
        # In production, use actual cross-encoder model
        reranked = []

        for candidate in candidates:
            content = candidate.get("content", "")

            # Calculate simple similarity score
            similarity = self._calculate_similarity(query, content)

            # Combine with original score
            original_score = candidate.get("score", 0.0)
            combined_score = 0.7 * similarity + 0.3 * original_score

            reranked.append(
                {
                    **candidate,
                    "score": float(combined_score),
                    "original_score": original_score,
                }
            )

        # Sort by combined score
        reranked.sort(key=lambda x: x["score"], reverse=True)

        return reranked[:top_k]

    def _calculate_similarity(self, query: str, document: str) -> float:
        """
        Calculate query-document similarity.

        Args:
            query: Query text
            document: Document text

        Returns:
            Similarity score (0-1)
        """
        # Simple word overlap similarity
        query_words = set(query.lower().split())
        doc_words = set(document.lower().split())

        if not query_words or not doc_words:
            return 0.0

        intersection = query_words.intersection(doc_words)
        union = query_words.union(doc_words)

        return len(intersection) / len(union) if union else 0.0


class HybridRetriever:
    """
    Combines semantic + keyword search with reciprocal rank fusion and reranking.

    Pipeline:
    1. Semantic search (vector similarity)
    2. Keyword search (BM25)
    3. Reciprocal Rank Fusion (merge results)
    4. Rerank top candidates
    """

    def __init__(self, semantic_retriever, config: Optional[Dict[str, Any]] = None):
        """
        Initialize hybrid retriever.

        Args:
            semantic_retriever: Existing semantic retriever (e.g., SimpleRetriever)
            config: Optional configuration
        """
        self.config = config or {}
        self.semantic_retriever = semantic_retriever

        # Initialize BM25
        self.bm25_retriever = BM25Retriever(
            k1=self.config.get("bm25_k1", 1.5), b=self.config.get("bm25_b", 0.75)
        )

        # Initialize reranker
        self.reranker = CrossEncoderReranker()

        # RRF parameter
        self.rrf_k = self.config.get("rrf_k", 60)

        logger.info("HybridRetriever initialized")

    async def index_documents(self, documents: List[Dict[str, Any]]):
        """
        Index documents for both semantic and keyword search.

        Args:
            documents: List of documents to index
        """
        logger.info(f"Indexing {len(documents)} documents...")

        # Index for semantic search
        if hasattr(self.semantic_retriever, "add_documents"):
            await self.semantic_retriever.add_documents(documents)

        # Index for BM25
        self.bm25_retriever.index_documents(documents)

        logger.info("Indexing complete")

    async def retrieve(
        self,
        query: str,
        query_embedding: Optional[torch.Tensor] = None,
        top_k: int = 10,
        fusion_weights: Optional[Tuple[float, float]] = None,
    ) -> List[RetrievalResult]:
        """
        Retrieve documents using hybrid search.

        Args:
            query: Search query text
            query_embedding: Optional pre-computed query embedding
            top_k: Number of results to return
            fusion_weights: Optional (semantic_weight, keyword_weight) tuple

        Returns:
            List of retrieval results
        """
        if fusion_weights is None:
            fusion_weights = (0.6, 0.4)  # Default: 60% semantic, 40% keyword

        # Step 1: Semantic search
        semantic_results = []
        if query_embedding is not None:
            try:
                semantic_docs = await self.semantic_retriever.retrieve(
                    query_embedding=query_embedding,
                    top_k=top_k * 2,  # Get more candidates
                )
                semantic_results = [
                    {
                        "content": doc.content,
                        "score": doc.score,
                        "metadata": doc.metadata,
                        "source": "semantic",
                        "rank": idx,
                    }
                    for idx, doc in enumerate(semantic_docs)
                ]
            except Exception as e:
                logger.warning(f"Semantic search failed: {e}")

        # Step 2: Keyword search (BM25)
        keyword_results = []
        try:
            keyword_results = self.bm25_retriever.search(query, top_k=top_k * 2)
        except Exception as e:
            logger.warning(f"Keyword search failed: {e}")

        # Step 3: Reciprocal Rank Fusion
        merged_results = self._reciprocal_rank_fusion(
            semantic_results, keyword_results, weights=fusion_weights
        )

        # Step 4: Rerank top candidates
        candidates = merged_results[: top_k * 2]  # Get top 2x for reranking
        reranked = await self.reranker.rerank(query, candidates, top_k=top_k)

        # Convert to RetrievalResult objects
        final_results = []
        for rank, result in enumerate(reranked):
            final_results.append(
                RetrievalResult(
                    content=result["content"],
                    score=result["score"],
                    metadata=result.get("metadata", {}),
                    source="hybrid",
                    rank=rank,
                )
            )

        logger.info(f"Retrieved {len(final_results)} hybrid results")

        return final_results

    def _reciprocal_rank_fusion(
        self,
        semantic_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]],
        weights: Tuple[float, float] = (0.6, 0.4),
    ) -> List[Dict[str, Any]]:
        """
        Merge results using Reciprocal Rank Fusion.

        RRF formula: score = sum(weight / (k + rank))

        Args:
            semantic_results: Results from semantic search
            keyword_results: Results from keyword search
            weights: (semantic_weight, keyword_weight)

        Returns:
            Merged and sorted results
        """
        semantic_weight, keyword_weight = weights

        # Build document scores using RRF
        doc_scores = {}

        # Add semantic scores
        for result in semantic_results:
            content = result["content"]
            rank = result.get("rank", 0)
            score = semantic_weight / (self.rrf_k + rank + 1)

            if content not in doc_scores:
                doc_scores[content] = {
                    "content": content,
                    "rrf_score": 0.0,
                    "semantic_score": result.get("score", 0.0),
                    "keyword_score": 0.0,
                    "metadata": result.get("metadata", {}),
                    "sources": [],
                }

            doc_scores[content]["rrf_score"] += score
            doc_scores[content]["sources"].append("semantic")

        # Add keyword scores
        for result in keyword_results:
            content = result["content"]
            rank = result.get("rank", 0)
            score = keyword_weight / (self.rrf_k + rank + 1)

            if content not in doc_scores:
                doc_scores[content] = {
                    "content": content,
                    "rrf_score": 0.0,
                    "semantic_score": 0.0,
                    "keyword_score": result.get("score", 0.0),
                    "metadata": result.get("metadata", {}),
                    "sources": [],
                }

            doc_scores[content]["rrf_score"] += score
            doc_scores[content]["keyword_score"] = result.get("score", 0.0)
            doc_scores[content]["sources"].append("keyword")

        # Convert to list and sort by RRF score
        merged = list(doc_scores.values())
        merged.sort(key=lambda x: x["rrf_score"], reverse=True)

        # Use RRF score as the primary score
        for doc in merged:
            doc["score"] = doc["rrf_score"]

        return merged


def create_hybrid_retriever(
    semantic_retriever, config: Optional[Dict[str, Any]] = None
) -> HybridRetriever:
    """
    Factory function to create hybrid retriever.

    Args:
        semantic_retriever: Existing semantic retriever
        config: Optional configuration

    Returns:
        Configured HybridRetriever instance
    """
    return HybridRetriever(semantic_retriever, config)
