"""
Benchmark script for Cappy Intelligence Layer

Run with: python scripts/run_benchmarks.py
"""

import asyncio
import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import config
from ml.evaluation.metrics import IntelligenceMetrics

print("=" * 70)
print("CAPPY INTELLIGENCE LAYER - BENCHMARK SUITE")
print("=" * 70)
print()


async def benchmark_token_optimization():
    """Benchmark token optimization performance"""
    print("1. Token Optimization Benchmark")
    print("-" * 70)

    from core.processors.token_optimizer import TokenOptimizer

    optimizer = TokenOptimizer(config)
    metrics = IntelligenceMetrics()

    # Test cases
    test_texts = [
        "Short query",
        "Medium length query about machine learning and artificial intelligence",
        ("Long context " * 100),  # ~200 words
    ]

    processing_times = []

    for i, text in enumerate(test_texts, 1):
        start = time.time()
        tokens = optimizer.count_tokens(text)
        latency = time.time() - start

        processing_times.append(latency)
        print(
            f"   Test {i}: {len(text)} chars → {tokens} tokens ({latency*1000:.2f}ms)"
        )

    latency_metrics = metrics.calculate_latency_metrics(processing_times)
    print(f"\n   Mean latency: {latency_metrics['mean_latency']*1000:.2f}ms")
    print(f"   P95 latency:  {latency_metrics['p95_latency']*1000:.2f}ms")
    print()

    return latency_metrics


async def benchmark_context_processing():
    """Benchmark context processing performance"""
    print("2. Context Processing Benchmark")
    print("-" * 70)

    from core.processors.context_processor import ContextProcessor

    processor = ContextProcessor(config)
    metrics = IntelligenceMetrics()

    # Test cases with varying complexity
    test_cases = [
        {
            "name": "Simple",
            "docs": [{"content": "Test doc", "score": 0.9, "metadata": {}}],
            "history": [],
            "entities": [],
        },
        {
            "name": "Medium",
            "docs": [
                {"content": f"Document {i}", "score": 0.9 - i * 0.1, "metadata": {}}
                for i in range(5)
            ],
            "history": [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi!"},
            ],
            "entities": [{"text": "AI", "type": "TECH"}],
        },
        {
            "name": "Complex",
            "docs": [
                {
                    "content": f"Document {i}" * 10,
                    "score": 0.9 - i * 0.05,
                    "metadata": {},
                }
                for i in range(10)
            ],
            "history": [{"role": "user", "content": f"Message {i}"} for i in range(5)],
            "entities": [{"text": f"Entity{i}", "type": "TYPE"} for i in range(10)],
        },
    ]

    processing_times = []

    for test in test_cases:
        start = time.time()
        context = await processor.build_context(
            query="Test query",
            retrieved_docs=test["docs"],
            conversation_history=test["history"],
            entities=test["entities"],
        )
        latency = time.time() - start

        processing_times.append(latency)
        print(
            f"   {test['name']:10s}: {len(context.text)} chars, {len(context.sources)} sources ({latency*1000:.2f}ms)"
        )

    latency_metrics = metrics.calculate_latency_metrics(processing_times)
    print(f"\n   Mean latency: {latency_metrics['mean_latency']*1000:.2f}ms")
    print()

    return latency_metrics


async def benchmark_feature_engineering():
    """Benchmark feature engineering performance"""
    print("3. Feature Engineering Benchmark")
    print("-" * 70)

    import numpy as np
    from ml.feature_engineering import FeatureEngineer

    engineer = FeatureEngineer()
    metrics = IntelligenceMetrics()

    # Test cases
    test_texts = [
        "Simple test",
        "This is a more complex test with multiple sentences. It has questions? And exclamations!",
        ("This is a very long document. " * 50),
    ]

    processing_times = []

    for i, text in enumerate(test_texts, 1):
        start = time.time()

        # Extract various features
        text_features = engineer.extract_text_features(text)

        # With embeddings
        embeddings = np.random.rand(384)
        vector = engineer.create_feature_vector(text, embeddings=embeddings)

        latency = time.time() - start
        processing_times.append(latency)

        print(
            f"   Test {i}: {len(text_features)} features, vector shape {vector.shape} ({latency*1000:.2f}ms)"
        )

    latency_metrics = metrics.calculate_latency_metrics(processing_times)
    print(f"\n   Mean latency: {latency_metrics['mean_latency']*1000:.2f}ms")
    print()

    return latency_metrics


async def benchmark_pipeline():
    """Benchmark query pipeline performance"""
    print("4. Query Pipeline Benchmark")
    print("-" * 70)

    from pipelines.query_pipeline import QueryPipeline

    pipeline = QueryPipeline(config)

    print(f"   Pipeline stages: {pipeline.get_pipeline_info()['total_stages']}")
    print(f"   Version: {pipeline.get_pipeline_info()['version']}")

    # Pipeline is tested through orchestrator integration
    print(f"   ✅ Pipeline ready for integration")
    print()

    return {}


def generate_benchmark_report(results):
    """Generate comprehensive benchmark report"""
    print("=" * 70)
    print("BENCHMARK REPORT")
    print("=" * 70)
    print()

    for benchmark_name, metrics in results.items():
        if not metrics:
            continue

        print(f"{benchmark_name}:")
        if "mean_latency" in metrics:
            print(f"  Mean latency:    {metrics['mean_latency']*1000:.2f}ms")
            print(f"  Median latency:  {metrics['median_latency']*1000:.2f}ms")
            print(f"  P95 latency:     {metrics['p95_latency']*1000:.2f}ms")
            print(f"  P99 latency:     {metrics['p99_latency']*1000:.2f}ms")
        print()

    print("=" * 70)
    print("Baseline Performance Established")
    print("=" * 70)


async def run_all_benchmarks():
    """Run all benchmarks"""
    results = {}

    try:
        results["Token Optimization"] = await benchmark_token_optimization()
    except Exception as e:
        print(f"   ❌ Token optimization benchmark failed: {e}\n")

    try:
        results["Context Processing"] = await benchmark_context_processing()
    except Exception as e:
        print(f"   ❌ Context processing benchmark failed: {e}\n")

    try:
        results["Feature Engineering"] = await benchmark_feature_engineering()
    except Exception as e:
        print(f"   ❌ Feature engineering benchmark failed: {e}\n")

    try:
        results["Pipeline"] = await benchmark_pipeline()
    except Exception as e:
        print(f"   ❌ Pipeline benchmark failed: {e}\n")

    generate_benchmark_report(results)


if __name__ == "__main__":
    asyncio.run(run_all_benchmarks())
