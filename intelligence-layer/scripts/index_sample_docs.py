"""
Script to index sample documents for testing
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.orchestrator import IntelligenceOrchestrator
from core.config import load_config


# Sample documents about ML/AI
SAMPLE_DOCUMENTS = [
    "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.",
    "Deep learning is a type of machine learning based on artificial neural networks with multiple layers.",
    "Neural networks are computing systems inspired by biological neural networks that constitute animal brains.",
    "Supervised learning is a machine learning approach where models are trained on labeled data.",
    "Unsupervised learning algorithms discover hidden patterns in data without labeled responses.",
    "Reinforcement learning is an area of machine learning where agents learn to make decisions by interacting with an environment.",
    "Natural language processing (NLP) is a branch of AI that helps computers understand and process human language.",
    "Computer vision enables computers to derive meaningful information from digital images and videos.",
    "Transfer learning is a technique where a model trained on one task is reused as the starting point for a model on a different task.",
    "Transformer models have revolutionized NLP with their attention mechanisms and parallel processing capabilities."
]


async def index_documents():
    """Index sample documents"""

    print("📚 Indexing Sample Documents\n")

    # Initialize
    config = load_config()
    orch = IntelligenceOrchestrator(config)

    # Ensure models loaded
    await orch._ensure_models_loaded()

    if orch.retriever is None:
        print("❌ Retriever not available. Please check Qdrant connection.")
        return

    print(f"📝 Indexing {len(SAMPLE_DOCUMENTS)} documents...\n")

    # Generate embeddings
    print("1️⃣ Generating embeddings...")
    embeddings = await orch.embedding_engine.encode_documents(SAMPLE_DOCUMENTS)
    print(f"✅ Generated {len(embeddings)} embeddings\n")

    # Index documents
    print("2️⃣ Uploading to Qdrant...")
    metadata = [{'topic': 'ml_basics', 'index': i} for i in range(len(SAMPLE_DOCUMENTS))]

    await orch.retriever.index_documents(
        documents=SAMPLE_DOCUMENTS,
        embeddings=embeddings,
        metadata=metadata
    )

    # Verify
    print("\n3️⃣ Verifying indexing...")
    info = await orch.retriever.get_collection_info()
    print(f"Collection: {info['name']}")
    print(f"Points: {info.get('points_count', 'N/A')}")
    print(f"Vectors: {info.get('vectors_count', 'N/A')}")

    # Test retrieval
    print("\n4️⃣ Testing retrieval...")
    test_query = "What is deep learning?"
    query_emb = await orch.embedding_engine.encode_queries(test_query)
    results = await orch.retriever.retrieve(query_emb, top_k=3)

    print(f"Query: {test_query}")
    print(f"Retrieved {len(results)} documents:")
    for i, doc in enumerate(results, 1):
        print(f"  {i}. Score: {doc.score:.3f} - {doc.content[:60]}...")

    # Cleanup
    await orch.shutdown()

    print("\n✅ Indexing complete!")


if __name__ == "__main__":
    asyncio.run(index_documents())
