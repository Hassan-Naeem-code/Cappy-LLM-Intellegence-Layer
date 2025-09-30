# Cappy - Intelligent LLM Layer

Cappy is a sophisticated personal LLM with an intelligence layer that enhances traditional language model responses through ML, deep learning, and neural networks.

## 🚀 Features

- **Claude-like Interface**: Clean, modern chat interface built with Next.js
- **Intelligence Layer**: Advanced ML/DL processing for enhanced responses
- **RAG Implementation**: Retrieval Augmented Generation for contextual responses
- **Multi-modal Support**: Text, images, and document processing
- **Token Management**: Daily 1000 token limit per user
- **Graph Knowledge**: Neo4j for complex relationship modeling
- **Vector Search**: Qdrant for semantic similarity and retrieval
- **Real-time Chat**: WebSocket support for live conversations

## 🏗️ Architecture

```
├── frontend/          # Next.js React application
├── backend/           # FastAPI server
├── intelligence-layer/ # ML/DL processing engine
├── shared/            # Shared types and utilities
└── docker/           # Container configurations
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
- **JWT**: Authentication and authorization

### Intelligence Layer
- **PyTorch**: Deep learning framework
- **Transformers**: Hugging Face models
- **spaCy**: Advanced NLP processing
- **scikit-learn**: Machine learning utilities

### Databases
- **Neo4j**: Graph database for relationships
- **Qdrant**: Vector database for embeddings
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

3. **Setup Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

4. **Setup Frontend**
```bash
cd frontend
npm install
npm run dev
```

5. **Setup Intelligence Layer**
```bash
cd intelligence-layer
pip install -r requirements.txt
python -m intelligence_layer.main
```

## 📁 Project Structure

### Frontend (`/frontend`)
- Modern chat interface similar to Claude
- File upload and preview capabilities
- Token usage tracking
- Responsive design for all devices

### Backend (`/backend`)
- RESTful API with FastAPI
- User authentication and session management
- Token counting and rate limiting
- File processing and storage

### Intelligence Layer (`/intelligence-layer`)
- Advanced NLP processing
- Context understanding and enhancement
- RAG implementation
- Response optimization

## 🤖 How Cappy Works

1. **User Input**: User sends query through Next.js interface
2. **Tokenization**: Input is tokenized and analyzed
3. **Context Retrieval**: RAG system retrieves relevant context
4. **Intelligence Processing**: ML/DL layer enhances understanding
5. **Response Generation**: Optimized response is generated
6. **Token Tracking**: Usage is tracked against daily limits

## 🔒 Token Management

- Each user gets 1000 tokens per day
- Tokens reset at midnight UTC
- Both input and output tokens are counted
- Premium features for token expansion (future)

## 🛡️ Security

- JWT-based authentication
- Rate limiting on all endpoints
- Input sanitization and validation
- CORS configuration for production

## 📊 Monitoring

- Real-time token usage tracking
- Performance metrics collection
- Error logging and monitoring
- User analytics dashboard

## 🚀 Deployment

Production deployment instructions with Docker containers, CI/CD pipelines, and cloud infrastructure setup.

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests.

---

Built with ❤️ by Hassan Naeem