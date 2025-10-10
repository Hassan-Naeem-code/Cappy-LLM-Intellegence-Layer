# Import all intelligence layer components
# Using try-except to handle both relative and absolute imports for pytest compatibility

try:
    # Try relative imports first (normal package usage)
    from .context_manager import ContextManager
    from .intelligence_layer import IntelligenceLayer
    from .neural_enhancer import NeuralEnhancer
    from .rag_engine import RAGEngine
    from .response_optimizer import ResponseOptimizer
    from .tokenization import AdvancedTokenizer
except ImportError:
    # Fallback to absolute imports (for pytest and direct module execution)
    try:
        from context_manager import ContextManager
        from intelligence_layer import IntelligenceLayer
        from neural_enhancer import NeuralEnhancer
        from rag_engine import RAGEngine
        from response_optimizer import ResponseOptimizer
        from tokenization import AdvancedTokenizer
    except ImportError:
        # If all imports fail, define placeholder classes to prevent import errors
        class ContextManager:
            pass

        class IntelligenceLayer:
            pass

        class NeuralEnhancer:
            pass

        class RAGEngine:
            pass

        class ResponseOptimizer:
            pass

        class AdvancedTokenizer:
            pass


__all__ = [
    "IntelligenceLayer",
    "AdvancedTokenizer",
    "RAGEngine",
    "ContextManager",
    "NeuralEnhancer",
    "ResponseOptimizer",
]
