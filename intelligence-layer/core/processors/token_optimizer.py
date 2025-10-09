"""
Token optimization for efficient context usage within daily limits
"""

import tiktoken
from typing import List, Tuple, Dict, Any
import torch
import numpy as np
from sentence_transformers import util
import re


class TokenOptimizer:
    """
    Optimizes token usage to stay within budget while maximizing context quality.
    Critical for the 1000 token/day limit.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize token optimizer.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.encoding = tiktoken.get_encoding("cl100k_base")

        # Reserve tokens for different parts
        self.response_reserve = config.get('tokens', {}).get('response_reserve', 200)
        self.system_reserve = config.get('tokens', {}).get('system_reserve', 50)

        print("✅ Token Optimizer initialized")

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text using tiktoken.

        Args:
            text: Input text

        Returns:
            Number of tokens
        """
        try:
            return len(self.encoding.encode(text))
        except Exception as e:
            # Fallback to word-based estimation
            return int(len(text.split()) * 1.3)

    def optimize_context(
        self,
        query: str,
        context: str,
        max_tokens: int
    ) -> str:
        """
        Optimize context to fit within token budget.

        Args:
            query: User query
            context: Retrieved context
            max_tokens: Maximum token budget

        Returns:
            Optimized context string
        """
        query_tokens = self.count_tokens(query)

        # Calculate available tokens for context
        available = max_tokens - query_tokens - self.response_reserve - self.system_reserve

        if available <= 0:
            return ""

        context_tokens = self.count_tokens(context)

        # If context fits, return as is
        if context_tokens <= available:
            return context

        # Otherwise, intelligently truncate
        return self._truncate_context(context, available)

    def _truncate_context(self, context: str, max_tokens: int) -> str:
        """
        Intelligently truncate context to fit token budget.
        Uses sentence-level truncation to maintain coherence.

        Args:
            context: Context to truncate
            max_tokens: Maximum tokens allowed

        Returns:
            Truncated context
        """
        # Split into sentences
        sentences = self._split_into_sentences(context)

        # Try to keep most relevant sentences
        selected_sentences = []
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)

            if current_tokens + sentence_tokens <= max_tokens:
                selected_sentences.append(sentence)
                current_tokens += sentence_tokens
            else:
                # Add partial sentence if space remains
                if current_tokens < max_tokens * 0.9:
                    remaining = max_tokens - current_tokens
                    truncated = self._truncate_to_tokens(sentence, remaining)
                    if truncated:
                        selected_sentences.append(truncated)
                break

        return ' '.join(selected_sentences)

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _truncate_to_tokens(self, text: str, max_tokens: int) -> str:
        """
        Truncate text to specific token count.

        Args:
            text: Text to truncate
            max_tokens: Maximum tokens

        Returns:
            Truncated text
        """
        tokens = self.encoding.encode(text)
        if len(tokens) <= max_tokens:
            return text

        truncated_tokens = tokens[:max_tokens]
        return self.encoding.decode(truncated_tokens)

    def rank_and_select_documents(
        self,
        query: str,
        documents: List[str],
        query_embedding: torch.Tensor,
        doc_embeddings: List[torch.Tensor],
        max_tokens: int
    ) -> List[str]:
        """
        Select most relevant documents within token budget using embeddings.

        Args:
            query: Query string
            documents: List of document strings
            query_embedding: Query embedding
            doc_embeddings: List of document embeddings
            max_tokens: Maximum tokens for all documents

        Returns:
            Selected documents
        """
        # Calculate relevance scores
        scores = []
        for doc_emb in doc_embeddings:
            score = util.cos_sim(query_embedding, doc_emb).item()
            scores.append(score)

        # Sort by relevance
        ranked_indices = np.argsort(scores)[::-1]

        # Greedily select documents
        selected_docs = []
        current_tokens = 0

        for idx in ranked_indices:
            doc = documents[idx]
            doc_tokens = self.count_tokens(doc)

            if current_tokens + doc_tokens <= max_tokens:
                selected_docs.append(doc)
                current_tokens += doc_tokens
            elif current_tokens < max_tokens * 0.8:
                # Try to fit truncated version
                remaining = max_tokens - current_tokens
                truncated = self._truncate_to_tokens(doc, remaining)
                if truncated:
                    selected_docs.append(truncated)
                    break

        return selected_docs

    def estimate_response_tokens(self, query_complexity: float) -> int:
        """
        Estimate tokens needed for response based on query complexity.

        Args:
            query_complexity: Complexity score (0-1)

        Returns:
            Estimated response tokens
        """
        base_tokens = 100
        max_tokens = 500

        estimated = int(base_tokens + (max_tokens - base_tokens) * query_complexity)
        return estimated

    def calculate_daily_usage(
        self,
        user_id: str,
        usage_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate user's daily token usage.

        Args:
            user_id: User identifier
            usage_history: List of usage records

        Returns:
            Usage statistics
        """
        total_tokens = sum(record.get('tokens', 0) for record in usage_history)
        daily_limit = self.config.get('tokens', {}).get('daily_limit', 1000)

        remaining = max(0, daily_limit - total_tokens)
        percentage = (total_tokens / daily_limit * 100) if daily_limit > 0 else 0

        return {
            'user_id': user_id,
            'tokens_used': total_tokens,
            'tokens_remaining': remaining,
            'daily_limit': daily_limit,
            'usage_percentage': round(percentage, 2),
            'can_query': remaining > 50  # Need at least 50 tokens
        }

    def optimize_for_budget(
        self,
        query: str,
        context_parts: List[Dict[str, Any]],
        remaining_tokens: int
    ) -> str:
        """
        Optimize multiple context parts to fit within remaining token budget.

        Args:
            query: User query
            context_parts: List of context parts with priorities
            remaining_tokens: Available token budget

        Returns:
            Optimized combined context
        """
        query_tokens = self.count_tokens(query)
        available = remaining_tokens - query_tokens - self.response_reserve

        if available <= 0:
            return ""

        # Sort by priority
        sorted_parts = sorted(
            context_parts,
            key=lambda x: x.get('priority', 0),
            reverse=True
        )

        # Allocate tokens proportionally to priority
        selected_parts = []
        current_tokens = 0

        for part in sorted_parts:
            content = part.get('content', '')
            priority = part.get('priority', 1.0)

            part_tokens = self.count_tokens(content)
            allocated = int(available * priority)

            if current_tokens + min(part_tokens, allocated) <= available:
                if part_tokens <= allocated:
                    selected_parts.append(content)
                    current_tokens += part_tokens
                else:
                    truncated = self._truncate_to_tokens(content, allocated)
                    selected_parts.append(truncated)
                    current_tokens += allocated

        return '\n\n'.join(selected_parts)
