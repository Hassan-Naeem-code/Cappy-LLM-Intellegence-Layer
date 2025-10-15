# 🔧 Fix: Ollama Model Not Loading Issue

## 🚨 Problem Identified

Your system is showing fallback responses because:

1. ❌ **Ollama model failed to load** - Timeout error during model loading
2. ❌ **Using wrong API** - Running `simple_api.py` instead of new `backend/main.py` 
3. ❌ **Redis cache bug** - AttributeError in RedisCache class

## ✅ Quick Fix (3 Steps)

### Step 1: Fix the Dockerfile Entry Point

The Dockerfile is using the wrong entry point. Update it:

```bash
# Open Dockerfile and change the CMD line at the bottom to:
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Step 2: Restart Ollama with More Memory

```bash
# Stop current containers
docker-compose down

# Edit docker-compose.yml and add memory limit to ollama service:
# Under ollama service, add:
#   deploy:
#     resources:
#       limits:
#         memory: 4G

# Or just restart ollama with more resources:
docker-compose up -d ollama

# Wait 30 seconds for model to load
sleep 30

# Verify model is loaded:
docker exec cappy-ollama ollama list
```

### Step 3: Rebuild and Restart API

```bash
# Rebuild the API container with fixed entry point
docker-compose build cappy-api

# Restart everything
docker-compose up -d

# Check logs to verify 3-bot layer started
docker-compose logs -f cappy-api | grep "Bot Layer"
```

## 🔍 Verify the Fix

Test that the 3-bot layer is working:

```bash
# Test 1: Check health
curl http://localhost:8001/health

# Test 2: Send a greeting (should use ChatBot directly)
curl -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'

# Test 3: Check which bot handled it
curl http://localhost:8001/api/stats | jq '.bot_layer'
```

**Expected response:**
- ✅ Fast response (<100ms for greetings)
- ✅ Shows "Conversational Bot" in metadata
- ✅ NO fallback message about "downloading model"

## 🎯 Alternative: Quick Manual Fix

If you want to fix immediately without rebuilding:

```bash
# 1. Stop containers
docker-compose down

# 2. Manually start Ollama and load model
docker-compose up -d ollama
sleep 15
docker exec -it cappy-ollama ollama pull llama3.2:3b
docker exec -it cappy-ollama ollama run llama3.2:3b "test"

# 3. Update Dockerfile CMD to use backend.main:app

# 4. Rebuild and start
docker-compose build cappy-api
docker-compose up -d

# 5. Test
curl -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'
```

## 📊 Why This Happens

The **fallback message** you saw is from `simple_api.py` line 275:

```python
mock_responses = [
    f"I'm Cappy, your AI assistant! You asked: '{request.query}'. 
    I'm currently downloading the LLaMA model..."
]
```

This fallback triggers when:
- Ollama fails to respond (timeout/connection error)
- Redis cache fails with AttributeError
- Model not loaded in memory

## 🎓 Root Causes

1. **Ollama Timeout**: Model is too large to load in 10 seconds with default memory
2. **Wrong Entry Point**: Dockerfile uses `simple_api.py` instead of `backend/main.py`
3. **Redis Bug**: RedisCache missing `prefix` attribute initialization

## 🚀 Expected Behavior After Fix

With the 3-bot layer properly running:

**Greeting Query** → ChatBot handles directly (no Ollama needed) → <100ms response
**Technical Query** → TechBot routes to intelligence layer → Ollama generates response
**Analytical Query** → AnalystBot processes with full intelligence stack

✅ No more "downloading model" fallback messages!
✅ Real AI responses from Ollama
✅ Fast direct responses from bots (25% of queries)

## 📝 Files to Update

1. **Dockerfile** - Change CMD to use `backend.main:app`
2. **docker-compose.yml** - Add memory limit to ollama (optional but recommended)
3. **intelligence-layer/utils/redis_cache.py** - Fix prefix attribute (if you want to use Redis)

Would you like me to make these changes for you?
