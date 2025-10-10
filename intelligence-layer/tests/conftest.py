"""
Pytest configuration for intelligence layer tests
"""

import sys
from pathlib import Path

import pytest

# Add the intelligence layer to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Check if required dependencies are available
def check_dependencies():
    """Check if all required dependencies are available"""
    try:
        import torch
        import numpy as np
        import httpx
        return True
    except ImportError:
        return False

DEPENDENCIES_AVAILABLE = check_dependencies()

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment"""
    if not DEPENDENCIES_AVAILABLE:
        pytest.skip("Required dependencies not available", allow_module_level=True)

# Skip marker for dependency-requiring tests
requires_deps = pytest.mark.skipif(
    not DEPENDENCIES_AVAILABLE,
    reason="Required dependencies (torch, numpy, httpx) not available"
)

# Mock configuration for tests
TEST_CONFIG = {
    "tokens": {
        "daily_limit": 1000,
        "response_reserve": 200,
        "system_reserve": 50,
        "max_context_length": 4000,
    },
    "neural": {
        "d_model": 384,
        "num_heads": 8,
        "dropout": 0.1
    },
    "embedding": {
        "model_name": "all-MiniLM-L6-v2",
        "dimension": 384
    }
}