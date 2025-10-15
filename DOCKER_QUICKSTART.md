# 🐳 Docker Quick Start - One Page Guide

## 🚀 Fastest Way to Run (3 Commands)

```bash
# 1. Make script executable (first time only)
chmod +x docker-start.sh

# 2. Run the automated setup script
./docker-start.sh

# 3. Done! Your 3-bot layer is running at http://localhost:8001
```

---

## 📋 Manual Setup (If You Prefer)

### Step 1: Download Ollama Model (First Time Only)
```bash
docker-compose up -d ollama
sleep 15
docker exec -it cappy-ollama ollama pull llama3.2:3b
```

### Step 2: Start All Services
```bash
docker-compose up -d
```

### Step 3: Verify
```bash
curl http://localhost:8001/health
# Should return: {"status":"healthy"}
```

---

## 🎯 Test the 3-Bot Layer

```bash
# Test 1: ChatBot (should respond in <1ms, no intelligence layer)
curl -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'

# Test 2: TechBot (will use intelligence layer)
curl -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "How to implement quicksort in Python?"}'

# Test 3: Get statistics
curl http://localhost:8001/api/stats | jq
```

---

## 🔗 Access Points

| Service | URL |
|---------|-----|
| **API** | http://localhost:8001 |
| **API Docs** | http://localhost:8001/docs |
| **Statistics** | http://localhost:8001/api/stats |
| **Grafana** | http://localhost:3000 (admin/admin123) |
| **Neo4j** | http://localhost:7474 (neo4j/password) |

---

## 🛠️ Common Commands

```bash
# View logs
docker-compose logs -f cappy-api

# Check status
docker-compose ps

# Stop everything
docker-compose down

# Restart API only
docker-compose restart cappy-api

# Rebuild after code changes
docker-compose up -d --build cappy-api

# Fresh start (deletes data!)
docker-compose down -v
docker-compose up -d
```

---

## 🐛 Troubleshooting

### API Won't Start?
```bash
# Check logs
docker-compose logs cappy-api

# Common fix: restart dependencies
docker-compose restart ollama postgres redis neo4j
sleep 10
docker-compose restart cappy-api
```

### Model Not Downloaded?
```bash
# Check if model exists
docker exec -it cappy-ollama ollama list

# Download if missing
docker exec -it cappy-ollama ollama pull llama3.2:3b
```

### Port Already in Use?
```bash
# Find what's using port 8001
lsof -i :8001

# Kill it or change port in docker-compose.yml
```

---

## ✅ Success Indicators

You're good when:
- ✓ `docker-compose ps` shows all services "Up"
- ✓ `curl http://localhost:8001/health` returns healthy
- ✓ Logs show: "Backend started with 3-Bot Layer"
- ✓ Test queries return bot metadata

---

## 📚 Full Documentation

- Complete guide: `DOCKER_GUIDE.md`
- Bot layer docs: `intelligence-layer/bots/README.md`
- Quick reference: `BOT_LAYER_QUICK_REF.md`

---

**Need Help?** Run: `./docker-start.sh` (it does everything automatically!)
