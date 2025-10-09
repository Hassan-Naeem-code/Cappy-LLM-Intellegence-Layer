# Neural Enhancement Layer v2 - Activation Guide

## 🎯 Overview

This guide explains how the Neural Enhancement Layer v2 activates and integrates the previously-defined neural architecture components into the Cappy Intelligence Layer's query processing pipeline.

---

## 📋 Table of Contents

1. [What Was Changed](#what-was-changed)
2. [Neural Architecture Flow](#neural-architecture-flow)
3. [How to Use](#how-to-use)
4. [How to Verify It's Working](#how-to-verify-its-working)
5. [Troubleshooting](#troubleshooting)
6. [Configuration](#configuration)
7. [Performance Optimization](#performance-optimization)
8. [API Reference](#api-reference)

---

## 🔧 What Was Changed

### The Problem

The intelligence layer had sophisticated neural architecture components defined in `dl/neural_architectures/`:
- ✅ `MultiModalFusion` - Defined but not used
- ✅ `AdaptiveAttention` - Defined but not used
- ✅ `MultiHeadCrossAttention` - Defined but not used
- ✅ `MemoryAugmentedNetwork` - Defined but not used

These components existed in code but were never actually called during query processing. The system had the infrastructure for advanced neural processing but wasn't leveraging it.

### What's Fixed Now

**Neural Enhancement Layer v2** (`neural_enhancer_v2.py`) now:

1. ✅ **Initializes** all 4 neural components on startup
2. ✅ **Activates** them in the query processing pipeline
3. ✅ **Processes** every query through the full neural stack
4. ✅ **Returns** enhanced prompts with confidence scores
5. ✅ **Tracks** neural activations for monitoring

**Integration Changes:**

- **orchestrator.py**: Added Stage 3.5 (Neural Enhancement) between context building and response generation
- **Metadata**: All query results now include `neural_enhancements`, `neural_confidence`, and `neural_activations`
- **Statistics**: System statistics now expose neural component information

---

## 🧠 Neural Architecture Flow

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER QUERY                                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
                ┌────────────────────────┐
                │  Text Feature          │
                │  Extraction            │
                │  (384-dim)             │
                └────────────┬───────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   MULTI-MODAL FUSION                               │
│  Combines: Text Features + Embeddings + Metadata → 512-dim        │
│  Component: MultiModalFusion                                       │
└────────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   ADAPTIVE ATTENTION                               │
│  Learns to balance 3 information sources                           │
│  Component: AdaptiveAttention (3 sources)                          │
└────────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   MEMORY-AUGMENTED NETWORK                         │
│  Retrieves similar past queries from 100-slot memory              │
│  Component: MemoryAugmentedNetwork (100 slots, 512-dim)           │
└────────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   CROSS-ATTENTION                                  │
│  Query attends to memory (8 attention heads)                       │
│  Component: MultiHeadCrossAttention (8 heads, 384-dim)            │
└────────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   NEURAL COMBINATION                               │
│  Weighted sum: 40% fusion + 30% attention + 20% memory + 10% cross│
└────────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                   ENHANCED PROMPT                                  │
│  + Original query + Context snippets + Neural emphasis            │
│  + Confidence score (0.0-1.0)                                      │
└─────────────────────────────┬──────────────────────────────────────┘
                              │
                              ▼
                   TO LLM FOR RESPONSE GENERATION
```

### Component Explanations

#### 1. **MultiModalFusion** (Text + Embeddings + Metadata → Unified)

**What it does:**
- Takes 3 different types of information (text stats, embeddings, user metadata)
- Projects them to the same dimensional space (512-dim)
- Learns optimal weights to combine them
- Outputs a unified representation

**Why it helps:**
- Different information types (text, numbers, embeddings) need different processing
- Learned fusion is better than simple concatenation
- Helps model understand multi-faceted queries

**Parameters:**
- Input: 384 (text) + 384 (embeddings) + 128 (metadata)
- Output: 512-dimensional fused representation

#### 2. **AdaptiveAttention** (Source Balancing)

**What it does:**
- Analyzes the query to determine which information source is most relevant
- Dynamically adjusts attention weights across text, embeddings, and metadata
- Learns which source to trust more for each type of query

**Why it helps:**
- Some queries need more context (high embedding weight)
- Some queries are simple (high text weight)
- Some queries depend on user history (high metadata weight)

**Parameters:**
- 3 information sources
- 512-dimensional representation

#### 3. **MemoryAugmentedNetwork** (Episodic Memory)

**What it does:**
- Maintains a 100-slot external memory of past query representations
- Uses attention to retrieve similar past queries
- Allows the system to "remember" and learn from previous interactions

**Why it helps:**
- Users often ask similar questions
- Past query patterns inform current processing
- Enables continual learning without retraining

**Parameters:**
- 100 memory slots
- 512-dimensional memory vectors
- 4 attention heads for memory access

#### 4. **MultiHeadCrossAttention** (Query-Memory Interaction)

**What it does:**
- Lets the current query attend to retrieved memories
- Uses 8 attention heads to capture different aspects of similarity
- Combines query information with relevant past patterns

**Why it helps:**
- Cross-attention is more sophisticated than simple retrieval
- Multiple heads capture different types of relevance
- Helps system understand query in context of past interactions

**Parameters:**
- 8 attention heads
- 384-dimensional query/key/value

---

## 🚀 How to Use

### Quick Start

```python
import asyncio
from core.orchestrator import IntelligenceOrchestrator

async def main():
    # Initialize orchestrator (neural enhancer loads automatically)
    orchestrator = IntelligenceOrchestrator()

    # Process a query (neural enhancement happens automatically)
    result = await orchestrator.process_query(
        query="What is machine learning?",
        user_id="user123",
        conversation_history=[]
    )

    # Check neural enhancement results
    print(f"Response: {result.response}")
    print(f"Confidence: {result.confidence}")
    print(f"Neural enhancements: {result.metadata.get('neural_enhancements', [])}")
    print(f"Neural confidence: {result.metadata.get('neural_confidence', 0)}")

    await orchestrator.shutdown()

asyncio.run(main())
```

### Direct Neural Enhancer Usage

```python
from neural_enhancer_v2 import NeuralEnhancer
import asyncio

async def main():
    # Initialize enhancer
    config = {
        'tokens': {'daily_limit': 1000},
        'neural': {'d_model': 384, 'num_heads': 8}
    }
    enhancer = NeuralEnhancer(config)

    # Enhance a query
    result = await enhancer.enhance_input(
        query="Explain neural networks",
        context={
            'user_id': 'user123',
            'conversation_length': 5,
            'context_relevance': 0.8
        },
        retrieved_context={
            'documents': [
                {'content': 'Neural networks are...'}
            ],
            'embeddings': query_embedding  # torch.Tensor
        }
    )

    # Access results
    print(f"Original: {result['original_query']}")
    print(f"Enhanced: {result['enhanced_prompt']}")
    print(f"Confidence: {result['confidence']:.3f}")
    print(f"Components used: {result['enhancements']}")

    # Monitor neural activations
    activations = result['neural_activations']
    print(f"Fusion strength: {activations['fusion_norm']:.4f}")
    print(f"Attention strength: {activations['attention_norm']:.4f}")

asyncio.run(main())
```

### With Custom Configuration

```python
config = {
    'tokens': {
        'daily_limit': 1000,
        'response_reserve': 200
    },
    'neural': {
        'd_model': 384,
        'num_heads': 8,
        'dropout': 0.1,
        'fusion_dim': 512,
        'memory_size': 100
    }
}

enhancer = NeuralEnhancer(config)
```

---

## ✅ How to Verify It's Working

### 1. Check Initialization Logs

When the orchestrator starts, you should see:

```
🧠 Initializing Neural Enhancement Layer v2...
   Device: cuda  # or 'cpu'
   ✅ MultiModalFusion initialized (384+384+128 → 512)
   ✅ AdaptiveAttention initialized (512d, 3 sources)
   ✅ MultiHeadCrossAttention initialized (384d, 8 heads)
   ✅ MemoryAugmentedNetwork initialized (100 slots, 512d)
🧠 Neural Enhancement Layer v2 ACTIVE
```

If you see this, all components loaded successfully.

### 2. Check Query Metadata

Process a query and inspect the metadata:

```python
result = await orchestrator.process_query("Test query", "user123")

# Should be True
assert result.metadata.get('neural_active') == True

# Should have 4 components
assert len(result.metadata.get('neural_enhancements', [])) == 4

# Should be between 0 and 1
assert 0 <= result.metadata.get('neural_confidence', 0) <= 1

# Should have activation values
activations = result.metadata.get('neural_activations', {})
assert 'fusion_norm' in activations
assert 'attention_norm' in activations
assert 'memory_norm' in activations
assert 'cross_attention_norm' in activations
```

### 3. Check Processing Logs

During query processing, you should see:

```
🧠 Neural enhancement applied: 4 components
🧠 Neural confidence: 0.73
```

### 4. Check Statistics

```python
stats = await orchestrator.get_statistics()

# Should be True
assert stats['components_loaded']['neural_enhancer'] == True

# Should have component info
assert 'neural_components' in stats

# Should show all 4 components
assert len(stats['neural_components']) == 4
```

### 5. Run Test Suite

```bash
pytest tests/test_neural_activation.py -v -s
```

All tests should pass:
- ✅ Initialization tests
- ✅ Component activation tests
- ✅ Enhancement functionality tests
- ✅ Error handling tests

---

## 🔍 Troubleshooting

### Issue: "Neural enhancer initialization failed"

**Possible causes:**
1. PyTorch not installed
2. Missing neural architecture files
3. Import path issues
4. CUDA issues on GPU machines

**Solutions:**
```bash
# Install PyTorch
pip install torch

# Verify files exist
ls dl/neural_architectures/fusion_networks.py
ls dl/neural_architectures/attention_layers.py
ls dl/neural_architectures/memory_networks.py

# Check import paths
python -c "from neural_enhancer_v2 import NeuralEnhancer; print('OK')"
```

### Issue: "CUDA out of memory"

**Solution 1:** Use CPU instead
```python
# In neural_enhancer_v2.py, force CPU:
self.device = torch.device('cpu')
```

**Solution 2:** Reduce batch size / memory size
```python
config = {
    'neural': {
        'memory_size': 50  # Reduce from 100
    }
}
```

### Issue: "Confidence always 0.0"

**Causes:**
- Neural processing failed and fallback was used
- Check logs for warnings

**Solution:**
```python
# Check if fallback was used
if result.get('fallback_used'):
    print("Neural processing failed, using fallback")
```

### Issue: "Components not being called"

**Verify:**
```bash
# Run component activation test
pytest tests/test_neural_activation.py::TestNeuralComponentsActive -v
```

**Check:**
- Are all 4 components in `neural_enhancements` list?
- Are activation values non-zero?

### Issue: "Import errors"

**Common fixes:**
```bash
# Add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or in Python
import sys
sys.path.insert(0, '.')
```

---

## ⚙️ Configuration

### Neural Architecture Parameters

```yaml
# config/settings.yaml

neural:
  # Model dimension (must match embedding dimension)
  d_model: 384

  # Number of attention heads (must divide d_model evenly)
  num_heads: 8

  # Dropout rate (0.0 = no dropout, 0.5 = high dropout)
  dropout: 0.1

  # Fusion network output dimension
  fusion_dim: 512

  # Attention configuration
  attention:
    multi_head_enabled: true
    adaptive_enabled: true
    num_sources: 3

  # Memory network configuration
  memory_network:
    enabled: true
    memory_size: 100      # Number of memory slots
    num_heads: 4          # Heads for memory attention
    max_episodes: 100     # Max episodic memories
```

### Enabling/Disabling Components

To disable specific components, modify `neural_enhancer_v2.py`:

```python
# In enhance_input method, comment out unwanted components:

# Disable adaptive attention
# adapted = self.adaptive_attention(fused.unsqueeze(1), sources)
adapted = fused.unsqueeze(1)  # Bypass

# Disable memory network
# memory_output = self.memory_network(adapted, update=False)
memory_output = adapted  # Bypass

# Disable cross-attention
# cross_attended = self.cross_attention(query, context)
cross_attended = query  # Bypass
```

### Performance Tuning

**For Speed:**
```python
config = {
    'neural': {
        'd_model': 256,         # Smaller dimension
        'num_heads': 4,         # Fewer heads
        'memory_size': 50,      # Smaller memory
        'dropout': 0.0          # No dropout in inference
    }
}
```

**For Quality:**
```python
config = {
    'neural': {
        'd_model': 768,         # Larger dimension
        'num_heads': 12,        # More heads
        'memory_size': 200,     # Larger memory
        'dropout': 0.2          # More regularization
    }
}
```

**For Low Memory:**
```python
config = {
    'neural': {
        'memory_size': 25,      # Minimal memory
        'fusion_dim': 256,      # Smaller fusion
        'num_heads': 4          # Fewer heads
    }
}
```

---

## 🚀 Performance Optimization

### CPU vs CUDA

**CPU (Default):**
- Works everywhere
- ~50-100ms per enhancement
- Good for development/testing

**CUDA (If Available):**
- 5-10x faster
- ~5-10ms per enhancement
- Recommended for production

**To force CUDA:**
```python
# In neural_enhancer_v2.py
def _setup_device(self):
    return torch.device('cuda')  # Remove CPU fallback
```

### Batch Processing

For multiple queries, process in batch:

```python
# Instead of:
for query in queries:
    result = await enhancer.enhance_input(query, ...)

# Do:
# (Requires modifying enhance_input to accept batches)
results = await enhancer.enhance_batch(queries, ...)
```

### Caching

Cache neural outputs for repeated queries:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_enhance(query_hash, context_hash):
    return enhancer.enhance_input(query, context, ...)
```

---

## 📚 API Reference

### NeuralEnhancer

**Methods:**

#### `__init__(config: Dict[str, Any])`

Initialize neural enhancer with configuration.

**Parameters:**
- `config`: Configuration dictionary

#### `async enhance_input(query, context, retrieved_context) -> Dict`

Enhance a query using neural processing.

**Parameters:**
- `query` (str): User query
- `context` (dict): Context with user_id, conversation_length, etc.
- `retrieved_context` (dict): Retrieved documents and embeddings

**Returns:**
```python
{
    'enhanced_prompt': str,        # Neurally enhanced query
    'confidence': float,           # 0.0-1.0 confidence score
    'enhancements': List[str],     # Applied components
    'neural_activations': dict,    # Activation values
    'original_query': str          # Original query
}
```

#### `get_component_info() -> Dict`

Get information about loaded neural components.

**Returns:**
```python
{
    'fusion_network': {'type': str, 'params': int, 'device': str},
    'adaptive_attention': {...},
    'cross_attention': {...},
    'memory_network': {...}
}
```

---

## 📊 Monitoring

### Log Neural Activations

```python
import logging

logging.basicConfig(level=logging.INFO)

# Will log all neural operations
result = await enhancer.enhance_input(...)
```

### Track Performance

```python
import time

start = time.time()
result = await enhancer.enhance_input(...)
latency = time.time() - start

print(f"Neural enhancement took {latency*1000:.2f}ms")
```

### Monitor Memory Usage

```python
import torch

if torch.cuda.is_available():
    memory_allocated = torch.cuda.memory_allocated() / 1024**2
    print(f"GPU memory: {memory_allocated:.2f} MB")
```

---

## 🎓 Best Practices

1. **Always check `neural_active` before relying on neural features**
2. **Monitor confidence scores** - low confidence may indicate issues
3. **Log neural activations** for debugging and optimization
4. **Use CPU for testing**, CUDA for production
5. **Cache results** for repeated queries
6. **Tune hyperparameters** based on your use case
7. **Run tests regularly** to ensure components stay active

---

## 📝 License & Credits

- Neural Enhancement Layer v2: Cappy Intelligence Team
- PyTorch: Facebook AI Research
- Architecture inspired by: Transformer, Neural Turing Machines, Memory Networks

---

**Last Updated:** 2025-10-09
**Version:** 2.0 (Active Neural Integration)
