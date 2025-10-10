"""
Manual integration test for new intelligence layer components
Run with: python tests/manual_test_components.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 70)
print("CAPPY INTELLIGENCE LAYER - COMPONENT INTEGRATION TEST")
print("=" * 70)
print()

# Test Configuration
TEST_CONFIG = {
    "tokens": {
        "daily_limit": 1000,
        "response_reserve": 200,
        "system_reserve": 50,
        "max_context_length": 4000,
    },
    "neural": {"d_model": 384, "num_heads": 8, "dropout": 0.1},
    "pipeline": {
        "version": "1.0",
        "query_pipeline": {
            "stages": [
                {
                    "name": "query_understanding",
                    "enabled": True,
                    "timeout": 2.0,
                    "required": True,
                },
                {
                    "name": "retrieval",
                    "enabled": True,
                    "timeout": 5.0,
                    "required": True,
                },
                {
                    "name": "context_building",
                    "enabled": True,
                    "timeout": 2.0,
                    "required": True,
                },
                {
                    "name": "response_generation",
                    "enabled": True,
                    "timeout": 10.0,
                    "required": True,
                },
            ]
        },
    },
}


def test_token_optimizer():
    """Test TokenOptimizer"""
    print("1. Testing TokenOptimizer...")
    try:
        from core.processors.token_optimizer import TokenOptimizer

        optimizer = TokenOptimizer(TEST_CONFIG)

        # Test token counting
        text = (
            "This is a test query about machine learning and artificial intelligence."
        )
        tokens = optimizer.count_tokens(text)
        print(f"   ✅ Token counting: {tokens} tokens")

        # Test context optimization
        long_context = "AI is transforming the world. " * 100
        optimized = optimizer.optimize_context(
            "What is AI?", long_context, max_tokens=100
        )
        optimized_tokens = optimizer.count_tokens(optimized)
        print(
            f"   ✅ Context optimization: {optimized_tokens} tokens (from {optimizer.count_tokens(long_context)})"
        )

        # Test daily usage
        usage_stats = optimizer.calculate_daily_usage("test_user", [{"tokens": 300}])
        print(
            f"   ✅ Daily usage tracking: {usage_stats['tokens_remaining']}/{usage_stats['daily_limit']} remaining"
        )

        return True
    except Exception as e:
        print(f"   ❌ TokenOptimizer failed: {e}")
        return False


async def test_context_processor():
    """Test ContextProcessor"""
    print("\n2. Testing ContextProcessor...")
    try:
        from core.processors.context_processor import ContextProcessor

        processor = ContextProcessor(TEST_CONFIG)

        # Test context building
        retrieved_docs = [
            {"content": "AI is artificial intelligence", "score": 0.9, "metadata": {}},
            {"content": "ML is machine learning", "score": 0.8, "metadata": {}},
        ]
        history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi!"},
        ]
        entities = [{"text": "AI", "type": "TECH"}]

        context = await processor.build_context(
            "What is AI?", retrieved_docs, history, entities
        )

        print(
            f"   ✅ Context building: {len(context.text)} chars, {len(context.sources)} sources"
        )
        print(f"   ✅ Entities: {context.entities}")

        # Test context merging
        merged = processor.merge_contexts(["Context 1", "Context 2"], [0.7, 0.3])
        print(f"   ✅ Context merging: {len(merged)} chars")

        return True
    except Exception as e:
        print(f"   ❌ ContextProcessor failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_feature_engineer():
    """Test FeatureEngineer"""
    print("\n3. Testing FeatureEngineer...")
    try:
        import numpy as np
        from ml.feature_engineering import FeatureEngineer

        engineer = FeatureEngineer()

        # Test text features
        text_features = engineer.extract_text_features(
            "This is a test! How does it work?"
        )
        print(f"   ✅ Text features: {len(text_features)} features extracted")

        # Test conversation features
        conv_features = engineer.extract_conversation_features(
            [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi there!"},
            ]
        )
        print(f"   ✅ Conversation features: {conv_features['turn_count']} turns")

        # Test feature vector
        embeddings = np.random.rand(384)
        vector = engineer.create_feature_vector("Test", embeddings=embeddings)
        print(f"   ✅ Feature vector: shape {vector.shape}")

        return True
    except Exception as e:
        print(f"   ❌ FeatureEngineer failed: {e}")
        return False


def test_model_registry():
    """Test ModelRegistry"""
    print("\n4. Testing ModelRegistry...")
    try:
        import os
        import tempfile

        from ml.model_registry import ModelRegistry

        # Use temporary file
        temp_file = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        registry = ModelRegistry(temp_file.name)

        # Register model
        model_id = registry.register_model(
            "test_model", "embedding", "1.0.0", "/path/to/model"
        )
        print(f"   ✅ Model registered: {model_id}")

        # List models
        models = registry.list_models()
        print(f"   ✅ Listed models: {len(models)} model(s)")

        # Cleanup
        os.remove(temp_file.name)

        return True
    except Exception as e:
        print(f"   ❌ ModelRegistry failed: {e}")
        return False


def test_metrics():
    """Test IntelligenceMetrics"""
    print("\n5. Testing IntelligenceMetrics...")
    try:
        from ml.evaluation.metrics import IntelligenceMetrics

        metrics = IntelligenceMetrics()

        # Test retrieval metrics
        retrieved = [{"id": f"doc{i}"} for i in range(1, 6)]
        relevant = ["doc2", "doc4", "doc6"]
        retrieval_metrics = metrics.calculate_retrieval_metrics(
            retrieved, relevant, k=5
        )
        print(f"   ✅ Retrieval metrics: P@5={retrieval_metrics['precision@5']:.3f}")

        # Test latency metrics
        latencies = [0.5, 0.8, 1.2, 0.6, 0.9]
        latency_metrics = metrics.calculate_latency_metrics(latencies)
        print(f"   ✅ Latency metrics: mean={latency_metrics['mean_latency']:.3f}s")

        # Test token efficiency
        tokens = [100, 150, 120, 200]
        token_metrics = metrics.calculate_token_efficiency_metrics(tokens)
        print(
            f"   ✅ Token efficiency: {token_metrics['estimated_daily_queries']} queries/day"
        )

        return True
    except Exception as e:
        print(f"   ❌ IntelligenceMetrics failed: {e}")
        return False


def test_query_pipeline():
    """Test QueryPipeline"""
    print("\n6. Testing QueryPipeline...")
    try:
        from pipelines.query_pipeline import QueryPipeline

        pipeline = QueryPipeline(TEST_CONFIG)

        # Get pipeline info
        info = pipeline.get_pipeline_info()
        print(f"   ✅ Pipeline initialized: {info['total_stages']} stages")
        print(f"   ✅ Stages: {[s['name'] for s in info['stages']]}")

        return True
    except Exception as e:
        print(f"   ❌ QueryPipeline failed: {e}")
        import traceback

        traceback.print_exc()
        return False


async def test_orchestrator_integration():
    """Test orchestrator integration"""
    print("\n7. Testing Orchestrator Integration...")
    try:
        from core.orchestrator import IntelligenceOrchestrator

        # Initialize orchestrator
        orchestrator = IntelligenceOrchestrator(TEST_CONFIG)

        # Check statistics
        stats = await orchestrator.get_statistics()
        print(f"   ✅ Orchestrator initialized")
        print(f"   ✅ Pipeline mode: {stats['pipeline_enabled']}")
        print(
            f"   ✅ Components loaded: {sum(stats['components_loaded'].values())}/{len(stats['components_loaded'])}"
        )

        # Test token stats
        token_stats = orchestrator.get_user_token_stats("test_user")
        print(
            f"   ✅ Token tracking: {token_stats['tokens_remaining']} tokens remaining"
        )

        await orchestrator.shutdown()

        return True
    except Exception as e:
        print(f"   ❌ Orchestrator integration failed: {e}")
        import traceback

        traceback.print_exc()
        return False


async def run_all_tests():
    """Run all tests"""
    print("Starting component tests...\n")

    results = []

    # Run synchronous tests
    results.append(("TokenOptimizer", test_token_optimizer()))
    results.append(("ContextProcessor", await test_context_processor()))
    results.append(("FeatureEngineer", test_feature_engineer()))
    results.append(("ModelRegistry", test_model_registry()))
    results.append(("IntelligenceMetrics", test_metrics()))
    results.append(("QueryPipeline", test_query_pipeline()))
    results.append(("Orchestrator", await test_orchestrator_integration()))

    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:25s} {status}")

    print("=" * 70)
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("=" * 70)

    return passed == total


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
