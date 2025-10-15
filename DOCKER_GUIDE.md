# 🐳 Docker Deployment Guide - Cappy with 3-Bot Layer

## 🚀 Quick Start (3 Steps)

### Step 1: Start Docker Desktop
```bash
# Make sure Docker Desktop is running
# You should see the Docker icon in your menu bar (macOS)
```

### Step 2: Pull Ollama Model (First Time Only)
```bash
# Start just Ollama to download the model
docker-compose up -d ollama

# Wait 10 seconds for Ollama to start
sleep 10

# Download the llama3.2:3b model (this takes 5-10 minutes)
docker exec -it cappy-ollama ollama pull llama3.2:3b

# Verify model is downloaded
docker exec -it cappy-ollama ollama list
```

### Step 3: Start All Services
```bash
# Start all services (with 3-bot layer!)
docker-compose up -d

# Watch the logs to see services starting
docker-compose logs -f cappy-api
```

**That's it!** Your system is now running with the 3-bot layer.

---

## 📋 Complete Setup Guide

### Prerequisites

1. **Docker Desktop** installed and running
   - Download: https://www.docker.com/products/docker-desktop
   - macOS: Install and start from Applications
   - Verify: `docker --version`

2. **8GB+ RAM available** (recommended)
   - Docker Desktop → Preferences → Resources
   - Allocate at least 8GB RAM

3. **20GB+ disk space** (for models and databases)

---

## 🔧 Step-by-Step Setup

### 1. Prepare Environment (Optional)
```bash
cd /Users/muhammadhassannaeem/Desktop/LLM-Intellegence-Layer

# Create .env file for custom configuration (optional)
cat > .env << 'EOF'
# Database Credentials
POSTGRES_USER=cappy_user
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_DB=cappy

# Neo4j Credentials
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password_here

# Grafana Admin Password
GRAFANA_PASSWORD=your_grafana_password_here
EOF

# Note: If you skip this, default passwords will be used
```

### 2. Start Ollama and Download Model
```bash
# Start Ollama service only
docker-compose up -d ollama

# Wait for Ollama to be ready
echo "Waiting for Ollama to start..."
sleep 15

# Download the LLM model (llama3.2:3b - ~2GB)
docker exec -it cappy-ollama ollama pull llama3.2:3b

# Verify model download
docker exec -it cappy-ollama ollama list
# Should show: llama3.2:3b
```

**Note:** This step only needs to be done once. The model is saved in a Docker volume.

### 3. Start All Services
```bash
# Start all services including 3-bot layer
docker-compose up -d

# This will start:
# - Cappy API (with 3-bot layer + intelligence layer)
# - Ollama (LLM)
# - Qdrant (vector database)
# - Neo4j (graph database)
# - Redis (cache)
# - PostgreSQL (user data)
# - Prometheus (monitoring)
# - Grafana (dashboards)
# - And more...
```

### 4. Wait for Services to Initialize
```bash
# Watch the API logs
docker-compose logs -f cappy-api

# You should see:
# "🚀 Initializing Cappy with 3-Bot Layer..."
# "✅ TechBot (technical)"
# "✅ ChatBot (conversational)"
# "✅ AnalystBot (analytical)"
# "✅ Backend started with 3-Bot Layer + Intelligence Layer"
```

**Wait until you see:** "Backend started with 3-Bot Layer"

### 5. Test the System
```bash
# Test health endpoint
curl http://localhost:8001/health

# Should return: {"status":"healthy"}

# Test with a query (3-bot layer will route it!)
curl -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello! How are you?"
  }'

# Response includes bot information:
# {
#   "message": "Hello! How can I help you today?",
#   "intelligence_metadata": {
#     "bot_used": "ChatBot",
#     "bot_type": "conversational",
#     "routing_confidence": 0.90,
#     "intelligence_layer_used": false
#   }
# }
```

---

## 🎯 Service Access

Once running, you can access:

| Service | URL | Purpose |
|---------|-----|---------|
| **API** | http://localhost:8001 | Main API with 3-bot layer |
| **API Docs** | http://localhost:8001/docs | Interactive API documentation |
| **Health Check** | http://localhost:8001/health | Service health status |
| **Stats** | http://localhost:8001/api/stats | Bot + Intelligence stats |
| **Grafana** | http://localhost:3000 | Monitoring dashboards |
| **Prometheus** | http://localhost:9091 | Metrics |
| **Neo4j Browser** | http://localhost:7474 | Knowledge graph UI |
| **Ollama** | http://localhost:11434 | LLM API |

### Default Credentials

**Grafana:**
- Username: `admin`
- Password: `admin123` (or from .env)

**Neo4j:**
- Username: `neo4j`
- Password: `password` (or from .env)

**PostgreSQL:**
- Username: `cappy_user`
- Password: `cappy_password` (or from .env)
- Database: `cappy`

---

## 🧪 Testing the 3-Bot Layer

### Test 1: Greeting (ChatBot)
```bash
curl -X POST http://localhost:8001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Hello!",
    "user_id": "test_user"
  }' | jq

# Expected:
# - bot_used: "ChatBot"
# - routing_confidence: ~0.90
# - intelligence_layer_used: false (direct response!)
```

### Test 2: Technical Query (TechBot)
```bash
curl -X POST http://localhost:8001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to implement quicksort in Python?",
    "user_id": "test_user"
  }' | jq

# Expected:
# - bot_used: "TechBot"
# - routing_confidence: ~0.90
# - intelligence_layer_used: true (complex query)
```

### Test 3: Analytical Query (AnalystBot)
```bash
curl -X POST http://localhost:8001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Compare machine learning vs deep learning",
    "user_id": "test_user"
  }' | jq

# Expected:
# - bot_used: "AnalystBot"
# - routing_confidence: ~0.88
# - intelligence_layer_used: true
```

### Test 4: Get Statistics
```bash
curl http://localhost:8001/api/stats | jq

# Shows:
# - Bot layer statistics (routing, usage, performance)
# - Intelligence layer statistics
# - Per-bot metrics
```

---

## 📊 Monitoring

### View Logs
```bash
# All services
docker-compose logs -f

# Just API (with 3-bot layer)
docker-compose logs -f cappy-api

# Just Ollama
docker-compose logs -f ollama

# Last 100 lines
docker-compose logs --tail=100 cappy-api
```

### Check Service Status
```bash
# List all running services
docker-compose ps

# Should show all services as "Up"
```

### View Resource Usage
```bash
# Real-time stats
docker stats

# Shows CPU, memory, network usage per container
```

### Access Grafana Dashboards
```bash
# Open in browser
open http://localhost:3000

# Login with: admin / admin123
# Dashboards will show:
# - API performance
# - Bot routing statistics
# - Database metrics
# - System resources
```

---

## 🔄 Common Operations

### Stop All Services
```bash
docker-compose down

# Keeps data (volumes preserved)
```

### Stop and Remove All Data
```bash
# WARNING: This deletes all data!
docker-compose down -v

# Use this for a fresh start
```

### Restart a Specific Service
```bash
# Restart just the API
docker-compose restart cappy-api

# Restart Ollama
docker-compose restart ollama
```

### View Service Logs in Real-Time
```bash
# Follow logs for specific service
docker-compose logs -f cappy-api

# Follow logs for multiple services
docker-compose logs -f cappy-api ollama
```

### Execute Commands in Containers
```bash
# Access API container shell
docker exec -it cappy-api bash

# Run Python in API container
docker exec -it cappy-api python

# Test Ollama directly
docker exec -it cappy-ollama ollama run llama3.2:3b "Hello!"
```

### Update Services
```bash
# Rebuild and restart services
docker-compose up -d --build

# This rebuilds the image with latest code
```

---

## 🐛 Troubleshooting

### Issue 1: Docker Desktop Not Running
```bash
# Check if Docker is running
docker info

# If error, start Docker Desktop from Applications
```

### Issue 2: Port Already in Use
```bash
# Find what's using port 8001
lsof -i :8001

# Kill the process or change port in docker-compose.yml
# Change "8001:8001" to "8002:8001"
```

### Issue 3: Ollama Model Not Downloaded
```bash
# Check if model exists
docker exec -it cappy-ollama ollama list

# If empty, download model
docker exec -it cappy-ollama ollama pull llama3.2:3b
```

### Issue 4: API Not Starting
```bash
# Check API logs for errors
docker-compose logs cappy-api

# Common issues:
# 1. Ollama not ready → Wait 30 seconds and restart
# 2. Database connection failed → Check postgres/neo4j logs
# 3. Import errors → Rebuild image: docker-compose build cappy-api
```

### Issue 5: Out of Memory
```bash
# Check Docker memory allocation
docker info | grep Memory

# Increase in Docker Desktop:
# Preferences → Resources → Memory → 8GB+
```

### Issue 6: Services Won't Start
```bash
# Check service dependencies
docker-compose ps

# Ensure required services are up:
# - ollama (must be Up)
# - postgres (must be Up)
# - redis (must be Up)
# - neo4j (must be Up)

# Start dependencies first
docker-compose up -d ollama postgres redis neo4j qdrant
sleep 30
docker-compose up -d cappy-api
```

### Issue 7: Health Check Failing
```bash
# Check health status
docker-compose ps

# If unhealthy, check logs
docker-compose logs cappy-api

# Restart service
docker-compose restart cappy-api
```

---

## 🔧 Advanced Configuration

### Custom Ollama Model
```bash
# Download different model
docker exec -it cappy-ollama ollama pull llama3.2:1b  # Smaller
docker exec -it cappy-ollama ollama pull llama3.2:7b  # Larger

# Update docker-compose.yml or .env
# OLLAMA_MODEL=llama3.2:7b
```

### Scale Services
```bash
# Run multiple API instances
docker-compose up -d --scale cappy-api=3

# Note: Need load balancer for this to work properly
```

### Custom Environment Variables
```bash
# Edit .env file
cat > .env << 'EOF'
# API Configuration
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=llama3.2:3b
LOG_LEVEL=DEBUG

# Bot Layer Configuration  
BOT_ROUTING_THRESHOLD=0.3
BOT_FALLBACK_ENABLED=true

# Intelligence Layer
DAILY_TOKEN_LIMIT=10000
EMBEDDING_MODEL=all-MiniLM-L6-v2
EOF

# Restart services to apply
docker-compose down
docker-compose up -d
```

### Volume Management
```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect llm-intellegence-layer_cappy_data

# Backup volume
docker run --rm -v llm-intellegence-layer_cappy_data:/data \
  -v $(pwd):/backup alpine tar czf /backup/cappy_backup.tar.gz /data

# Restore volume
docker run --rm -v llm-intellegence-layer_cappy_data:/data \
  -v $(pwd):/backup alpine tar xzf /backup/cappy_backup.tar.gz -C /
```

---

## 📈 Performance Optimization

### For Development (Fast but uses more resources)
```bash
# In docker-compose.yml, cappy-api service:
environment:
  - LOG_LEVEL=DEBUG
  - RELOAD=true  # Auto-reload on code changes
```

### For Production (Optimized)
```bash
# In docker-compose.yml, cappy-api service:
environment:
  - LOG_LEVEL=WARNING
  - WORKERS=4  # Multiple worker processes
  - RELOAD=false
```

### Reduce Memory Usage
```bash
# Use smaller Ollama model
docker exec -it cappy-ollama ollama pull llama3.2:1b

# Or use fewer services (comment out in docker-compose.yml):
# - elasticsearch
# - minio
# - loki
```

---

## ✅ Verification Checklist

- [ ] Docker Desktop is running
- [ ] All services started: `docker-compose ps` (all show "Up")
- [ ] Ollama model downloaded: `docker exec -it cappy-ollama ollama list`
- [ ] API health check passes: `curl http://localhost:8001/health`
- [ ] Bot routing works: Test queries return bot metadata
- [ ] Logs show no errors: `docker-compose logs cappy-api`
- [ ] Can access Grafana: http://localhost:3000
- [ ] Can access API docs: http://localhost:8001/docs

---

## 🎉 What You Have Running

When all services are up, you have:

✅ **Cappy API** with 3-bot layer + intelligence layer
✅ **Ollama** with llama3.2:3b model
✅ **3 Specialized Bots** (Technical, Conversational, Analytical)
✅ **Neural Enhancement Layer** with embeddings
✅ **Knowledge Graph** (Neo4j)
✅ **Hybrid RAG** (Qdrant + BM25)
✅ **Continuous Learning** pipeline
✅ **Monitoring** (Prometheus + Grafana)
✅ **Caching** (Redis)
✅ **User Data Storage** (PostgreSQL)

**All accessible via API at:** http://localhost:8001

---

## 📚 Next Steps

1. **Test the API:** Try different queries to see bot routing
2. **View Metrics:** Open Grafana dashboards at http://localhost:3000
3. **Read API Docs:** Interactive docs at http://localhost:8001/docs
4. **Monitor Logs:** Watch `docker-compose logs -f cappy-api`
5. **Integrate Frontend:** Point your Next.js frontend to http://localhost:8001

---

## 🆘 Quick Reference

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f cappy-api

# Check status
docker-compose ps

# Test API
curl http://localhost:8001/health

# Get stats
curl http://localhost:8001/api/stats

# Restart API
docker-compose restart cappy-api

# Rebuild and restart
docker-compose up -d --build cappy-api

# Clean slate (deletes data!)
docker-compose down -v
docker-compose up -d
```

---

**Status:** ✅ Ready to Deploy with Docker!

**Documentation:**
- Quick Start: This file
- API Docs: http://localhost:8001/docs (after starting)
- Bot Layer: `intelligence-layer/bots/README.md`
