# Cappy Intelligence Layer

Advanced ML/DL processing engine for Cappy LLM.

## 🚀 Quick Start

### 1. Installation

```bash
# From project root
chmod +x setup.sh
./setup.sh
```

### 2. Configuration

```bash
cd intelligence-layer
../scripts/setup-secure-env.sh
# Edit .env with your settings
```

### 3. Start Services

```bash
# Start databases
docker-compose up -d

# In intelligence-layer directory
source venv/bin/activate
python -m pytest tests/ -v

# Start backend (from backend directory)
cd ../backend
uvicorn main:app --reload --port 8000
```

### 4. Test API

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "user_id": "test_user"
  }'
```

## 📊 Features Implemented

✅ Embedding generation with sentence-transformers
✅ Configuration management
✅ Async query processing
✅ Token estimation
✅ Statistics tracking
✅ Backend integration
✅ Basic testing

## 🔧 Next Enhancements

The following will be added in subsequent phases:

- [ ] RAG retrieval system
- [ ] Intent classification
- [ ] Entity extraction (NER)
- [ ] Custom neural architectures
- [ ] Advanced caching
- [ ] Monitoring with Prometheus
- [ ] Fine-tuning capabilities

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_basic.py::test_basic_query_processing -v

# Run with coverage
pytest tests/ --cov=core --cov-report=html
```

## 🔌 API Endpoints

### POST /api/query
Process a query through intelligence layer

**Request:**
```json
{
  "query": "What is deep learning?",
  "user_id": "user123",
  "conversation_history": [],
  "max_tokens": 500
}
```

**Response:**
```json
{
  "response": "Generated response...",
  "intent": "general",
  "entities": [],
  "sources": [],
  "tokens_used": 150,
  "confidence": 0.75,
  "processing_time": 0.8,
  "metadata": {}
}
```

### GET /api/stats
Get intelligence layer statistics

## 📚 Architecture

```
intelligence-layer/
├── core/
│   ├── config.py          # Configuration management
│   ├── orchestrator.py    # Main coordinator
│   ├── models/
│   │   └── embedding_engine.py
│   └── processors/
├── rag/                   # Retrieval system (coming)
├── ml/                    # ML components (coming)
├── dl/                    # Deep learning (coming)
├── pipelines/             # Processing pipelines (coming)
├── utils/                 # Utilities (coming)
├── config/
│   └── settings.yaml
└── tests/
    └── test_basic.py
```

## 🛠️ Configuration

The intelligence layer is configured through `config/settings.yaml` and `.env` files.

### Key Configuration Options:

- **Models**: Embedding models, classification models, NER models
- **RAG**: Retrieval settings, ranking weights
- **Tokens**: Daily limits, context length
- **Databases**: Qdrant, Neo4j, Redis, PostgreSQL connections
- **Pipeline**: Caching, monitoring, timeout settings

## 🐛 Troubleshooting

### Models not downloading
```bash
# Manually download
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

### CUDA out of memory
```bash
# Use CPU instead
export DEVICE=cpu
```

### Connection errors
Check that all services are running:
```bash
docker-compose ps
```
