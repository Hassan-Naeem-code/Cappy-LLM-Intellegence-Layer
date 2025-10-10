"""
Evaluation metrics for intelligence layer
"""

import time
from typing import Any, Dict, List, Tuple

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support


class IntelligenceMetrics:
    """
    Metrics for evaluating intelligence layer performance.
    """

    def __init__(self):
        """Initialize metrics tracker"""
        self.metrics_history = []
        print("✅ Intelligence Metrics initialized")

    def calculate_retrieval_metrics(
        self,
        retrieved_docs: List[Dict[str, Any]],
        relevant_doc_ids: List[str],
        k: int = 10,
    ) -> Dict[str, float]:
        """
        Calculate retrieval metrics (Precision@K, Recall@K, MAP).

        Args:
            retrieved_docs: List of retrieved documents
            relevant_doc_ids: List of relevant document IDs
            k: Top-K for metrics

        Returns:
            Dictionary of retrieval metrics
        """
        # Get top-k retrieved doc IDs
        retrieved_ids = [doc.get("id", "") for doc in retrieved_docs[:k]]

        # Calculate metrics
        relevant_retrieved = set(retrieved_ids) & set(relevant_doc_ids)

        precision_at_k = len(relevant_retrieved) / k if k > 0 else 0
        recall_at_k = (
            len(relevant_retrieved) / len(relevant_doc_ids) if relevant_doc_ids else 0
        )
        f1_at_k = (
            2 * precision_at_k * recall_at_k / (precision_at_k + recall_at_k)
            if (precision_at_k + recall_at_k) > 0
            else 0
        )

        # Mean Average Precision
        average_precision = self._calculate_average_precision(
            retrieved_ids, relevant_doc_ids
        )

        return {
            f"precision@{k}": precision_at_k,
            f"recall@{k}": recall_at_k,
            f"f1@{k}": f1_at_k,
            "mean_average_precision": average_precision,
        }

    def _calculate_average_precision(
        self, retrieved_ids: List[str], relevant_ids: List[str]
    ) -> float:
        """Calculate Average Precision"""
        if not relevant_ids:
            return 0.0

        score = 0.0
        num_hits = 0.0

        for i, doc_id in enumerate(retrieved_ids):
            if doc_id in relevant_ids:
                num_hits += 1.0
                score += num_hits / (i + 1.0)

        return score / len(relevant_ids) if relevant_ids else 0.0

    def calculate_response_quality_metrics(
        self, response: str, reference: str = None, query: str = None
    ) -> Dict[str, float]:
        """
        Calculate response quality metrics.

        Args:
            response: Generated response
            reference: Reference/gold response (optional)
            query: Original query (optional)

        Returns:
            Dictionary of quality metrics
        """
        metrics = {
            "response_length": len(response.split()),
            "response_chars": len(response),
            "avg_word_length": (
                np.mean([len(w) for w in response.split()]) if response.split() else 0
            ),
        }

        # If reference provided, calculate similarity
        if reference:
            metrics["token_overlap"] = self._calculate_token_overlap(
                response, reference
            )

        # If query provided, calculate relevance indicators
        if query:
            query_words = set(query.lower().split())
            response_words = set(response.lower().split())
            metrics["query_word_coverage"] = (
                len(query_words & response_words) / len(query_words)
                if query_words
                else 0
            )

        return metrics

    def _calculate_token_overlap(self, text1: str, text2: str) -> float:
        """Calculate token overlap between two texts"""
        tokens1 = set(text1.lower().split())
        tokens2 = set(text2.lower().split())

        if not tokens1 or not tokens2:
            return 0.0

        intersection = tokens1 & tokens2
        union = tokens1 | tokens2

        return len(intersection) / len(union) if union else 0.0

    def calculate_latency_metrics(
        self, processing_times: List[float]
    ) -> Dict[str, float]:
        """
        Calculate latency metrics.

        Args:
            processing_times: List of processing times in seconds

        Returns:
            Dictionary of latency metrics
        """
        if not processing_times:
            return {
                "mean_latency": 0,
                "median_latency": 0,
                "p95_latency": 0,
                "p99_latency": 0,
            }

        return {
            "mean_latency": np.mean(processing_times),
            "median_latency": np.median(processing_times),
            "p95_latency": np.percentile(processing_times, 95),
            "p99_latency": np.percentile(processing_times, 99),
            "min_latency": np.min(processing_times),
            "max_latency": np.max(processing_times),
        }

    def calculate_token_efficiency_metrics(
        self, tokens_used: List[int], tokens_limit: int = 1000
    ) -> Dict[str, float]:
        """
        Calculate token efficiency metrics.

        Args:
            tokens_used: List of token counts
            tokens_limit: Daily token limit

        Returns:
            Dictionary of efficiency metrics
        """
        if not tokens_used:
            return {
                "avg_tokens_per_query": 0,
                "token_efficiency": 0,
                "estimated_daily_queries": 0,
            }

        avg_tokens = np.mean(tokens_used)

        return {
            "avg_tokens_per_query": avg_tokens,
            "median_tokens_per_query": np.median(tokens_used),
            "token_efficiency": tokens_limit / avg_tokens if avg_tokens > 0 else 0,
            "estimated_daily_queries": (
                int(tokens_limit / avg_tokens) if avg_tokens > 0 else 0
            ),
            "total_tokens_used": sum(tokens_used),
        }

    def record_evaluation(
        self,
        evaluation_name: str,
        metrics: Dict[str, float],
        metadata: Dict[str, Any] = None,
    ):
        """
        Record evaluation results.

        Args:
            evaluation_name: Name of the evaluation
            metrics: Dictionary of metrics
            metadata: Additional metadata
        """
        self.metrics_history.append(
            {
                "evaluation_name": evaluation_name,
                "metrics": metrics,
                "metadata": metadata or {},
                "timestamp": time.time(),
            }
        )

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all recorded metrics"""
        if not self.metrics_history:
            return {"message": "No metrics recorded"}

        return {
            "total_evaluations": len(self.metrics_history),
            "latest_evaluation": self.metrics_history[-1],
            "all_evaluations": self.metrics_history,
        }
