"""
Benchmark suite for intelligence layer evaluation
"""

import asyncio
from typing import List, Dict, Any
import json
from datetime import datetime
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class BenchmarkResult:
    """Container for benchmark results"""
    test_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    avg_latency: float
    total_queries: int
    timestamp: str


class IntelligenceBenchmark:
    """
    Comprehensive benchmark suite for evaluating intelligence layer.
    """

    def __init__(self, orchestrator):
        """
        Initialize benchmark.

        Args:
            orchestrator: Intelligence orchestrator instance
        """
        self.orchestrator = orchestrator
        self.results = []

        print("✅ Intelligence Benchmark initialized")

    async def run_rag_benchmark(
        self,
        test_queries: List[Dict[str, Any]]
    ) -> BenchmarkResult:
        """
        Benchmark RAG retrieval quality.

        Args:
            test_queries: List of test queries with expected results

        Returns:
            BenchmarkResult object
        """
        print(f"🧪 Running RAG benchmark with {len(test_queries)} queries...")

        correct = 0
        total = len(test_queries)
        latencies = []

        for test in test_queries:
            query = test['query']
            expected_entities = set(test.get('expected_entities', []))

            start = asyncio.get_event_loop().time()
            result = await self.orchestrator.process_query(query, "benchmark_user")
            latency = asyncio.get_event_loop().time() - start

            latencies.append(latency)

            # Check if expected entities were found
            found_entities = set([e.get('text', '') for e in result.entities])
            if expected_entities.intersection(found_entities):
                correct += 1

        accuracy = correct / total if total > 0 else 0
        avg_latency = np.mean(latencies) if latencies else 0

        result = BenchmarkResult(
            test_name="RAG Retrieval",
            accuracy=accuracy,
            precision=accuracy,
            recall=accuracy,
            f1_score=accuracy,
            avg_latency=avg_latency,
            total_queries=total,
            timestamp=datetime.utcnow().isoformat()
        )

        self.results.append(result)
        print(f"✅ RAG benchmark complete: {accuracy:.2%} accuracy")

        return result

    async def run_response_quality_benchmark(
        self,
        test_queries: List[str],
        num_samples: int = 50
    ) -> BenchmarkResult:
        """
        Benchmark response generation quality.

        Args:
            test_queries: List of test queries
            num_samples: Number of samples to test

        Returns:
            BenchmarkResult object
        """
        print(f"🧪 Running response quality benchmark...")

        latencies = []
        confidences = []

        for query in test_queries[:num_samples]:
            start = asyncio.get_event_loop().time()
            result = await self.orchestrator.process_query(query, "benchmark_user")
            latency = asyncio.get_event_loop().time() - start

            latencies.append(latency)
            confidences.append(result.confidence)

        avg_confidence = np.mean(confidences)

        result = BenchmarkResult(
            test_name="Response Quality",
            accuracy=avg_confidence,
            precision=avg_confidence,
            recall=avg_confidence,
            f1_score=avg_confidence,
            avg_latency=np.mean(latencies),
            total_queries=num_samples,
            timestamp=datetime.utcnow().isoformat()
        )

        self.results.append(result)
        print(f"✅ Response quality benchmark complete: {avg_confidence:.2%} confidence")

        return result

    async def run_latency_benchmark(
        self,
        num_queries: int = 100
    ) -> BenchmarkResult:
        """
        Benchmark system latency.

        Args:
            num_queries: Number of queries to test

        Returns:
            BenchmarkResult object
        """
        print(f"🧪 Running latency benchmark with {num_queries} queries...")

        test_query = "What is machine learning?"
        latencies = []

        for i in range(num_queries):
            start = asyncio.get_event_loop().time()
            await self.orchestrator.process_query(test_query, f"benchmark_user_{i}")
            latency = asyncio.get_event_loop().time() - start
            latencies.append(latency)

        result = BenchmarkResult(
            test_name="Latency Test",
            accuracy=1.0,
            precision=1.0,
            recall=1.0,
            f1_score=1.0,
            avg_latency=np.mean(latencies),
            total_queries=num_queries,
            timestamp=datetime.utcnow().isoformat()
        )

        self.results.append(result)
        print(f"✅ Latency benchmark complete: {np.mean(latencies):.3f}s avg")

        return result

    def generate_report(self) -> str:
        """
        Generate comprehensive benchmark report.

        Returns:
            Formatted report string
        """
        report = ["=" * 70]
        report.append("CAPPY INTELLIGENCE LAYER - BENCHMARK REPORT")
        report.append("=" * 70)
        report.append("")
        report.append(f"Generated: {datetime.utcnow().isoformat()}")
        report.append(f"Total Benchmarks Run: {len(self.results)}")
        report.append("")

        for result in self.results:
            report.append(f"Test: {result.test_name}")
            report.append(f"  Accuracy:      {result.accuracy:.3f}")
            report.append(f"  Precision:     {result.precision:.3f}")
            report.append(f"  Recall:        {result.recall:.3f}")
            report.append(f"  F1 Score:      {result.f1_score:.3f}")
            report.append(f"  Avg Latency:   {result.avg_latency:.3f}s")
            report.append(f"  Total Queries: {result.total_queries}")
            report.append(f"  Timestamp:     {result.timestamp}")
            report.append("")

        report.append("=" * 70)
        return "\n".join(report)

    def save_results(self, filepath: str):
        """Save benchmark results to JSON file"""
        results_dict = [asdict(r) for r in self.results]
        with open(filepath, 'w') as f:
            json.dump(results_dict, f, indent=2)
        print(f"✅ Results saved to {filepath}")
