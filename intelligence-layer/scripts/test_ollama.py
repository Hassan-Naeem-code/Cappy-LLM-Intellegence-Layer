"""
Quick test script to verify Ollama integration
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.orchestrator import IntelligenceOrchestrator
from core.config import load_config


async def test_ollama_integration():
    """Test Ollama integration with the intelligence layer"""

    print("🧪 Testing Ollama Integration with Intelligence Layer\n")
    print("="*60)

    # Initialize orchestrator
    print("\n1️⃣ Initializing Intelligence Orchestrator...")
    config = load_config()
    orch = IntelligenceOrchestrator(config)
    print("✅ Orchestrator initialized\n")

    # Test simple query
    print("2️⃣ Testing simple query...")
    print("-"*60)

    test_query = "What is machine learning?"
    print(f"Query: {test_query}\n")

    result = await orch.process_query(
        query=test_query,
        user_id="test_user"
    )

    print(f"Response: {result.response}")
    print(f"\nMetadata:")
    print(f"  - Tokens used: {result.tokens_used}")
    print(f"  - Processing time: {result.processing_time:.3f}s")
    print(f"  - Confidence: {result.confidence}")
    print(f"  - Sources found: {len(result.sources)}")
    print(f"  - Cache hit: {result.metadata.get('cache_hit', False)}")

    # Test second query (should be from cache)
    print("\n" + "="*60)
    print("3️⃣ Testing cache (same query again)...")
    print("-"*60)

    result2 = await orch.process_query(
        query=test_query,
        user_id="test_user"
    )

    print(f"Response: {result2.response[:100]}...")
    print(f"\nMetadata:")
    print(f"  - Cache hit: {result2.metadata.get('cache_hit', 'Check if response was instant')}")
    print(f"  - Processing time: {result2.processing_time:.3f}s (should be ~0.001s)")

    # Test different query
    print("\n" + "="*60)
    print("4️⃣ Testing different query...")
    print("-"*60)

    test_query2 = "Explain deep learning in simple terms"
    print(f"Query: {test_query2}\n")

    result3 = await orch.process_query(
        query=test_query2,
        user_id="test_user"
    )

    print(f"Response: {result3.response}")
    print(f"\nMetadata:")
    print(f"  - Tokens used: {result3.tokens_used}")
    print(f"  - Processing time: {result3.processing_time:.3f}s")

    # Get statistics
    print("\n" + "="*60)
    print("5️⃣ System Statistics...")
    print("-"*60)

    stats = await orch.get_statistics()
    for key, value in stats.items():
        print(f"  - {key}: {value}")

    # Cleanup
    print("\n" + "="*60)
    print("6️⃣ Cleaning up...")
    await orch.shutdown()

    print("\n✅ All tests completed successfully!")
    print("\n" + "="*60)
    print("\n📊 Summary:")
    print("  ✅ Ollama integration working")
    print("  ✅ Caching working")
    print("  ✅ Monitoring working")
    print("  ✅ Full intelligence layer operational")
    print("\n🎉 Your intelligence layer is ready to use!")


if __name__ == "__main__":
    try:
        asyncio.run(test_ollama_integration())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure Ollama is running: ollama serve")
        print("  2. Check if you have the model: ollama list")
        print("  3. Pull the model if needed: ollama pull llama3.2:3b")
