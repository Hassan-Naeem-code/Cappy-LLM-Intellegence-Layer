#!/bin/bash

# Fix and Restart Cappy with 3-Bot Layer
# This script rebuilds the Docker image and restarts all services

set -e  # Exit on error

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  🔧 Fixing Cappy Docker Setup - 3-Bot Layer Edition           ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Stop all containers
echo "🛑 Step 1: Stopping all containers..."
docker-compose down
echo "✅ Containers stopped"
echo ""

# Step 2: Remove old image to force rebuild
echo "🗑️  Step 2: Removing old API image..."
docker rmi llm-intellegence-layer-cappy-api:latest 2>/dev/null || echo "   (No old image to remove)"
echo "✅ Old image removed"
echo ""

# Step 3: Rebuild API with 3-bot layer
echo "🔨 Step 3: Building new image with 3-Bot Layer..."
echo "   This may take 2-3 minutes..."
docker-compose build --no-cache cappy-api
echo "✅ API image rebuilt with 3-Bot Layer"
echo ""

# Step 4: Start Ollama first and load model
echo "🤖 Step 4: Starting Ollama and loading model..."
docker-compose up -d ollama
echo "   Waiting 20 seconds for Ollama to initialize..."
sleep 20

echo "   Pulling llama3.2:3b model (if not already downloaded)..."
docker exec cappy-ollama ollama pull llama3.2:3b || echo "   Model already present"
echo "✅ Ollama ready with llama3.2:3b"
echo ""

# Step 5: Start all other services
echo "🚀 Step 5: Starting all services..."
docker-compose up -d
echo "   Waiting 30 seconds for services to initialize..."
sleep 30
echo "✅ All services started"
echo ""

# Step 6: Verify 3-bot layer is running
echo "🔍 Step 6: Verifying 3-Bot Layer..."
docker-compose logs cappy-api | grep "Bot Layer" | tail -5 || echo "   ⚠️  Bot layer logs not found yet, may still be starting..."
echo ""

# Step 7: Health check
echo "💊 Step 7: Running health checks..."
sleep 5

if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "   ✅ API is healthy"
else
    echo "   ⚠️  API not responding yet, give it another minute"
fi

if docker exec cappy-ollama ollama list | grep -q "llama3.2:3b"; then
    echo "   ✅ Ollama model loaded"
else
    echo "   ⚠️  Ollama model not loaded"
fi
echo ""

# Step 8: Quick test
echo "🧪 Step 8: Testing 3-Bot Layer..."
echo "   Sending test greeting to ConversationalBot..."
sleep 2

RESPONSE=$(curl -s -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}' 2>/dev/null)

if echo "$RESPONSE" | grep -q "downloading.*LLaMA"; then
    echo "   ❌ Still getting fallback message - API may need more time to start"
    echo "   Run this command to check logs:"
    echo "   docker-compose logs -f cappy-api"
elif echo "$RESPONSE" | grep -q "message"; then
    echo "   ✅ Bot layer responding correctly!"
    echo "   Response preview:"
    echo "$RESPONSE" | python3 -m json.tool 2>/dev/null | head -10 || echo "$RESPONSE" | head -3
else
    echo "   ⚠️  Unexpected response, checking logs:"
    docker-compose logs cappy-api --tail 10
fi
echo ""

# Summary
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  ✅ Setup Complete!                                             ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Services Running:"
docker-compose ps --format "table {{.Name}}\t{{.Status}}"
echo ""
echo "🌐 Access Points:"
echo "   API:       http://localhost:8001"
echo "   Docs:      http://localhost:8001/docs"
echo "   Stats:     http://localhost:8001/api/stats"
echo "   Grafana:   http://localhost:3000 (admin/admin123)"
echo ""
echo "🧪 Test Commands:"
echo "   # Test greeting (ConversationalBot)"
echo "   curl -X POST http://localhost:8001/api/chat/message -H 'Content-Type: application/json' -d '{\"message\": \"Hello!\"}'"
echo ""
echo "   # Test technical query (TechnicalBot)"
echo "   curl -X POST http://localhost:8001/api/chat/message -H 'Content-Type: application/json' -d '{\"message\": \"How to implement bubble sort in Python?\"}'"
echo ""
echo "   # Check bot statistics"
echo "   curl http://localhost:8001/api/stats | jq '.bot_layer'"
echo ""
echo "📝 Useful Commands:"
echo "   View logs:    docker-compose logs -f cappy-api"
echo "   Stop all:     docker-compose down"
echo "   Restart:      docker-compose restart cappy-api"
echo ""
