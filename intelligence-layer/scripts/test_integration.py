"""
Integration test script for intelligence layer
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.orchestrator import IntelligenceOrchestrator
from core.config import load_config


async def test_full_pipeline():
    """Test the complete intelligence pipeline"""

    print("🧪 Testing Cappy Intelligence Layer Integration\n")

    # Initialize orchestrator
    print("1️⃣ Initializing orchestrator...")
    config = load_config()
    orch = IntelligenceOrchestrator(config)
    print("✅ Orchestrator initialized\n")

    # Test queries
    test_queries = [
        "What is machine learning?",
        "Explain deep learning",
        "How do neural networks work?"
    ]

    print("2️⃣ Processing test queries...\n")
    for i, query in enumerate(test_queries, 1):
        print(f"Query {i}: {query}")

        result = await orch.process_query(
            query=query,
            user_id="test_user"
        )

        print(f"  Response: {result.response[:100]}...")
        print(f"  Tokens: {result.tokens_used}")
        print(f"  Time: {result.processing_time:.3f}s")
        print(f"  Sources: {len(result.sources)}")
        print()

    # Get statistics
    print("3️⃣ Getting statistics...\n")
    stats = await orch.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\n4️⃣ Testing retriever (if available)...")
    if orch.retriever:
        info = await orch.retriever.get_collection_info()
        print(f"  Collection info: {info}")
    else:
        print("  ⚠️ Retriever not available")

    # Cleanup
    print("\n5️⃣ Cleaning up...")
    await orch.shutdown()

    print("\n✅ All tests completed successfully!")


if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
