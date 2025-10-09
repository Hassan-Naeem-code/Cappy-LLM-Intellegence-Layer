"""
Basic tests for intelligence layer
"""

import pytest
import asyncio
from core.orchestrator import IntelligenceOrchestrator


@pytest.fixture
async def orchestrator():
    """Create orchestrator for testing"""
    orch = IntelligenceOrchestrator()
    yield orch
    await orch.shutdown()


@pytest.mark.asyncio
async def test_orchestrator_initialization():
    """Test orchestrator can be initialized"""
    orch = IntelligenceOrchestrator()
    assert orch is not None
    await orch.shutdown()


@pytest.mark.asyncio
async def test_basic_query_processing(orchestrator):
    """Test basic query processing"""
    result = await orchestrator.process_query(
        query="What is machine learning?",
        user_id="test_user"
    )

    assert result is not None
    assert result.response is not None
    assert len(result.response) > 0
    assert result.tokens_used > 0
    assert result.processing_time > 0


@pytest.mark.asyncio
async def test_embedding_generation(orchestrator):
    """Test embedding generation"""
    # Ensure models loaded
    await orchestrator._ensure_models_loaded()

    # Generate embeddings
    embedding = await orchestrator.embedding_engine.encode("test query")

    assert embedding is not None
    assert embedding.shape[-1] == 384  # Dimension of all-MiniLM-L6-v2


@pytest.mark.asyncio
async def test_statistics():
    """Test statistics tracking"""
    orch = IntelligenceOrchestrator()

    # Process a query
    await orch.process_query("test", "user1")

    stats = await orch.get_statistics()

    assert stats['total_queries'] == 1
    assert stats['total_tokens_used'] > 0

    await orch.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
