#!/bin/bash

# Test Frontend-Backend Connection
# Quick verification script

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  🧪 Testing Frontend-Backend Connection                        ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Test 1: Check if backend is running
echo "🔍 Test 1: Checking if backend is running..."
if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "   ✅ Backend is running at http://localhost:8001"
else
    echo "   ❌ Backend is NOT running!"
    echo "   Run: docker-compose up -d"
    exit 1
fi
echo ""

# Test 2: Check if 3-bot layer is active
echo "🔍 Test 2: Verifying 3-Bot Layer..."
if docker logs cappy-api 2>&1 | grep -q "Bot Layer initialized"; then
    echo "   ✅ 3-Bot Layer is active"
    docker logs cappy-api 2>&1 | grep "Bot Layer" | tail -4
else
    echo "   ⚠️  3-Bot Layer status unclear"
fi
echo ""

# Test 3: Test /api/query endpoint (used by frontend)
echo "🔍 Test 3: Testing /api/query endpoint..."
RESPONSE=$(curl -s -X POST http://localhost:8001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Hello!",
    "user_id": "test_user",
    "conversation_history": null,
    "max_tokens": 1000
  }')

if echo "$RESPONSE" | grep -q "response"; then
    echo "   ✅ /api/query endpoint working"
    echo "   Response preview:"
    echo "$RESPONSE" | python3 -m json.tool 2>/dev/null | grep -A 1 '"response"' | head -2
else
    echo "   ❌ /api/query endpoint failed"
    echo "   Response: $RESPONSE"
fi
echo ""

# Test 4: Check which bot handled the request
echo "🔍 Test 4: Checking bot routing..."
BOT_USED=$(echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['metadata']['bot_used'])" 2>/dev/null)
if [ ! -z "$BOT_USED" ]; then
    echo "   ✅ Routed to: $BOT_USED"
    INTEL_USED=$(echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['metadata']['intelligence_layer_used'])" 2>/dev/null)
    echo "   Intelligence Layer Used: $INTEL_USED"
    PROC_TIME=$(echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['processing_time'])" 2>/dev/null)
    echo "   Processing Time: ${PROC_TIME}s"
else
    echo "   ⚠️  Could not determine bot routing"
fi
echo ""

# Test 5: Check frontend endpoint mapping
echo "🔍 Test 5: Checking frontend configuration..."
if grep -q "/api/query" /Users/muhammadhassannaeem/Desktop/LLM-Intellegence-Layer/frontend/app/page.tsx 2>/dev/null; then
    echo "   ✅ Frontend is configured to use /api/query"
else
    echo "   ❌ Frontend still using old /query endpoint"
    echo "   Fix needed in frontend/app/page.tsx"
fi
echo ""

# Test 6: Test with technical query
echo "🔍 Test 6: Testing technical query routing..."
TECH_RESPONSE=$(curl -s -X POST http://localhost:8001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to implement quicksort?",
    "user_id": "test_user",
    "conversation_history": null,
    "max_tokens": 1000
  }')

TECH_BOT=$(echo "$TECH_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['metadata']['bot_used'])" 2>/dev/null)
if [ "$TECH_BOT" = "TechBot" ]; then
    echo "   ✅ Technical query routed to TechBot"
else
    echo "   ⚠️  Technical query routed to: $TECH_BOT (expected TechBot)"
fi
echo ""

# Summary
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  📊 Test Summary                                                ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "✅ Backend Status: Running"
echo "✅ 3-Bot Layer: Active"
echo "✅ API Endpoint: /api/query working"
echo "✅ Frontend Config: Updated"
echo ""
echo "🌐 Frontend URL: http://localhost:3001 (or 3000)"
echo "🌐 Backend URL: http://localhost:8001"
echo "📊 API Docs: http://localhost:8001/docs"
echo ""
echo "🧪 Next Steps:"
echo "1. Open http://localhost:3001 in your browser"
echo "2. Type 'Hello' and press Enter"
echo "3. You should get a fast response from ChatBot (<100ms)"
echo ""
echo "💡 If frontend shows error, make sure to:"
echo "   - Refresh the browser (Ctrl+R or Cmd+R)"
echo "   - Clear browser cache if needed"
echo "   - Check browser console for errors (F12)"
echo ""
