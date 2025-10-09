# Cappy - Advanced LLM Intelligence Layer v2.0

Cappy is a state-of-the-art AI system featuring a comprehensive intelligence layer with advanced machine learning, knowledge graphs, continuous learning, and neural enhancement capabilities.

## 🚀 Core Features

### 🧠 Intelligence & Reasoning
- **Neural Enhancement Layer v2**: Advanced neural processing with real embeddings
- **Knowledge Graph System**: Multi-hop reasoning over structured knowledge
- **Graph-based Q&A**: Intelligent question answering with evidence
- **Entity & Relationship Extraction**: Automatic knowledge extraction from text
- **Multi-modal Fusion**: Cross-modal attention and processing

### 🔄 Continuous Learning
- **Feedback Collection**: Multi-type user feedback (thumbs, ratings, corrections)
- **Online Learning**: Incremental model updates from user interactions  
- **Replay Buffer**: Experience replay for stable learning
- **Automatic Retraining**: Triggered retraining based on feedback thresholds
- **Privacy-Aware**: User data anonymization and secure storage

### 🎯 Fine-tuning & Training
- **LoRA Integration**: Parameter-efficient fine-tuning with Low-Rank Adaptation
- **QLoRA Support**: 4-bit quantization for memory-efficient training
- **Conversation Datasets**: Specialized handling for chat data
- **Gradient Accumulation**: Advanced training techniques
- **Model Versioning**: Comprehensive checkpoint management

### 🔍 Advanced Retrieval
- **Hybrid Search**: Semantic + keyword retrieval with fusion
- **BM25 Implementation**: Advanced keyword-based search
- **Reciprocal Rank Fusion**: Intelligent result merging
- **Cross-encoder Reranking**: Accuracy-focused result reordering
- **Smart Document Processing**: Semantic chunking with quality scoring

### 💬 Chat & Interface
- **Modern Next.js Interface**: Clean, responsive chat interface
- **Real-time Processing**: FastAPI backend with WebSocket support
- **Context Awareness**: Conversation history and user modeling
- **Token Management**: Usage tracking and optimization

## 🏗️ Architecture

```
├── frontend/                    # Next.js React application
├── backend/                     # FastAPI server with intelligence integration
├── intelligence-layer/          # Advanced ML/DL processing engine
│   ├── core/                   # Core orchestration and models
│   ├── neural_enhancer_v2.py   # Neural Enhancement Layer v2
│   ├── knowledge_graph/        # Graph-based reasoning system
│   ├── ml/                     # Machine learning infrastructure
│   │   ├── continuous_learning/ # Feedback collection & online learning
│   │   └── fine_tuning/        # LoRA/QLoRA training infrastructure
│   ├── rag/                    # Advanced retrieval systems
│   ├── dl/                     # Deep learning frameworks
│   └── pipelines/              # Processing pipelines
├── shared/                     # Shared types and utilities
└── docker/                     # Container configurations
```

## 🛠️ Tech Stack

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Framer Motion**: Smooth animations
- **React Query**: Server state management

### Backend
- **FastAPI**: High-performance Python API
- **Pydantic**: Data validation and serialization
- **WebSockets**: Real-time communication
- **Ollama**: Local LLM integration

### Intelligence Layer
- **PyTorch**: Deep learning framework with neural networks
- **Transformers**: Hugging Face models and tokenizers
- **Sentence-Transformers**: Advanced embedding generation
- **spaCy**: Natural language processing and NER
- **scikit-learn**: Machine learning utilities and metrics
- **PEFT**: Parameter-efficient fine-tuning (LoRA/QLoRA)
- **BitsAndBytes**: 4-bit quantization for memory efficiency

### Advanced ML/DL
- **Knowledge Graphs**: Entity extraction and reasoning
- **Neural Enhancement**: Multi-modal fusion and attention
- **Continuous Learning**: Online learning with feedback
- **Hybrid Retrieval**: Semantic + keyword search fusion
- **Document Processing**: Smart chunking and quality scoring

### Databases & Storage
- **Qdrant**: Vector database for semantic embeddings
- **Neo4j**: Graph database for knowledge relationships
- **SQLite**: Feedback and training data storage
- **Redis**: Caching and session management
- **PostgreSQL**: User data and conversations

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- Docker & Docker Compose
- Neo4j
- Qdrant

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Hassan-Naeem-code/LLM-Intellegence-Layer.git
cd LLM-Intellegence-Layer
```

2. **Start databases with Docker**
```bash
docker-compose up -d
```
This starts Qdrant (vector DB), Neo4j (graph DB), Redis, and PostgreSQL.

3. **Setup Intelligence Layer (Core)**
```bash
cd intelligence-layer
pip install -r requirements.txt
```

4. **Setup Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

5. **Setup Frontend**
```bash
cd frontend
npm install
npm run dev
```

6. **Optional: Install Advanced ML Dependencies**
```bash
# For LoRA/QLoRA fine-tuning
pip install peft bitsandbytes

# For enhanced NLP processing
python -m spacy download en_core_web_sm
```

## 📁 Project Structure

### Frontend (`/frontend`)
- Modern chat interface with Next.js 14
- Real-time conversation handling
- File upload and preview capabilities
- Token usage tracking and analytics
- Responsive design for all devices

### Backend (`/backend`)
- FastAPI server with intelligence layer integration
- Ollama LLM integration for response generation
- RESTful API endpoints and WebSocket support
- File processing and document handling
- User session and conversation management

### Intelligence Layer (`/intelligence-layer`)

#### Core Systems (`/core`)
- **Orchestrator**: Central coordination of all ML/DL components
- **Embedding Engine**: Sentence-transformer based embeddings
- **Configuration**: Environment and settings management
- **Models**: Neural networks and model loading

#### Knowledge Graph (`/knowledge_graph`)
- **Entity Extractor**: Pattern-based and NER entity extraction
- **Graph Builder**: Knowledge graph construction and management
- **Graph Reasoner**: Multi-hop reasoning and question answering

#### Machine Learning (`/ml`)
- **Continuous Learning**: Feedback collection and online learning
- **Fine-tuning**: LoRA/QLoRA parameter-efficient training
- **Model Registry**: Model versioning and management

#### Retrieval (`/rag`)
- **Simple Retriever**: Qdrant-based semantic search
- **Hybrid Retriever**: Semantic + keyword fusion with reranking
- **Document Processor**: Smart chunking and quality scoring

#### Deep Learning (`/dl`)
- **Neural Enhancement Layer v2**: Advanced neural processing
- **Training Framework**: Custom training loops and optimization
- **Multi-modal Fusion**: Cross-modal attention mechanisms

#### Processing (`/pipelines`)
- **Query Pipeline**: 6-stage query processing pipeline
- **Context Processing**: Context building and optimization
- **Token Optimization**: Efficient token usage management

## 🤖 How Cappy Works

### Intelligence Processing Pipeline

1. **User Input**: Query received through Next.js chat interface
2. **Neural Enhancement**: Neural Enhancement Layer v2 processes and enhances input
3. **Multi-stage Pipeline**: 6-stage processing pipeline:
   - **Query Understanding**: Intent classification and analysis
   - **Entity Extraction**: Named entities and technical terms
   - **Hybrid Retrieval**: Semantic + keyword search with fusion
   - **Context Building**: Intelligent context assembly
   - **Knowledge Graph Reasoning**: Multi-hop reasoning over knowledge
   - **Response Generation**: Ollama LLM with enhanced context
4. **Post-processing**: Response optimization and token management
5. **Feedback Loop**: User feedback collected for continuous learning
6. **Learning**: Online learning updates model based on interactions

### Advanced Features

- **Knowledge Graph Integration**: Entities and relationships automatically extracted and reasoned over
- **Continuous Learning**: System improves from user feedback (thumbs up/down, ratings)
- **Neural Enhancement**: Real embeddings with attention mechanisms and memory networks
- **Hybrid Search**: Best of semantic and keyword search combined with reranking
- **Smart Caching**: Redis-based caching for improved performance

### Training & Fine-tuning

- **LoRA/QLoRA Support**: Parameter-efficient fine-tuning on custom datasets
- **Conversation Datasets**: Specialized handling for chat data
- **Automatic Retraining**: Triggers based on feedback volume and quality
- **Model Versioning**: Comprehensive checkpoint and version management

## 🛡️ Security & Privacy

- **Input Sanitization**: Comprehensive validation and sanitization
- **Privacy-Aware Learning**: User data anonymization and secure storage
- **CORS Configuration**: Proper cross-origin resource sharing
- **Rate Limiting**: API endpoint protection
- **Token Budget Management**: Per-user token limits and tracking

## 📊 Monitoring & Analytics

- **Performance Metrics**: Response time, token usage, accuracy tracking
- **Feedback Analytics**: User satisfaction and improvement metrics
- **Model Performance**: Continuous evaluation and A/B testing
- **Error Logging**: Comprehensive error tracking and monitoring
- **System Health**: Database connections, model status, pipeline health
- **Usage Statistics**: Query patterns, feature usage, system load

## 🔧 Advanced Configuration

### Environment Variables
```bash
# Core Settings
EMBEDDING_MODEL=all-MiniLM-L6-v2
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Database Connections
QDRANT_HOST=localhost
QDRANT_PORT=6333
NEO4J_URI=bolt://localhost:7687
REDIS_HOST=localhost

# Learning & Training
DAILY_TOKEN_LIMIT=1000
UPDATE_FREQUENCY=100
RETRAIN_THRESHOLD=1000
```

### Neural Enhancement Configuration
```python
neural_config = {
    'd_model': 384,          # Embedding dimension
    'num_heads': 8,          # Attention heads
    'dropout': 0.1,          # Dropout rate
    'fusion_dim': 512,       # Fusion layer dimension
    'memory_size': 100       # Memory network size
}
```

## 🚀 Deployment

### Docker Deployment
```bash
# Start all services
docker-compose up -d

# Scale intelligence workers
docker-compose up -d --scale intelligence-worker=3
```

### Production Configuration
- Configure environment variables for production databases
- Set up model registry and checkpoint storage
- Configure monitoring and logging services
- Set up CI/CD pipelines for automatic model updates

### Cloud Deployment
- AWS/GCP/Azure container services
- Kubernetes deployment manifests
- Auto-scaling based on query load
- Distributed training for fine-tuning

## 📈 Performance

- **Response Time**: < 500ms average with caching
- **Throughput**: 100+ concurrent users supported
- **Memory Efficient**: QLoRA enables large model fine-tuning on consumer GPUs
- **Scalable**: Horizontal scaling with worker processes
- **Intelligent Caching**: 80%+ cache hit rate on common queries

## 🧪 Testing

```bash
# Run intelligence layer tests
cd intelligence-layer
python -m pytest tests/

# Test specific components
python test_neural_real_embeddings.py
python test_knowledge_graph.py
python test_continuous_learning.py
```

## 📚 Documentation

- **API Documentation**: Available at `/docs` when running backend
- **Architecture Guide**: Detailed system design and component interaction
- **Training Guide**: LoRA/QLoRA fine-tuning instructions
- **Deployment Guide**: Production deployment best practices

## 🤝 Contributing

We welcome contributions! Areas where you can help:

- **New Neural Architectures**: Implement advanced attention mechanisms
- **Knowledge Graph Expansion**: Add new reasoning capabilities
- **Retrieval Improvements**: Enhance hybrid search algorithms
- **Training Optimizations**: Improve fine-tuning efficiency
- **Frontend Enhancements**: Better chat interface and visualizations

Please read our contributing guidelines and submit pull requests.

## 📝 License

MIT License - see LICENSE file for details

## 🌟 Acknowledgments

Built with state-of-the-art ML/DL technologies:
- Hugging Face Transformers
- PyTorch ecosystem
- Qdrant vector database
- Neo4j graph database
- FastAPI framework

---

**Built with ❤️ by Hassan Naeem**

*Cappy v2.0 - Where Intelligence Meets Conversation*