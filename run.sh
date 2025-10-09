#!/bin/bash

# Cappy Intelligence Layer - Run Script

echo "🚀 Starting Cappy Intelligence Layer System"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start databases
echo "1️⃣ Starting databases..."
docker-compose up -d qdrant redis neo4j postgres
sleep 5
echo "✅ Databases started"
echo ""

# Activate virtual environment
echo "2️⃣ Activating Python environment..."
cd intelligence-layer
source venv/bin/activate 2>/dev/null || python3 -m venv venv && source venv/bin/activate
cd ..
echo "✅ Environment activated"
echo ""

# Start backend
echo "3️⃣ Starting backend..."
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..
echo "✅ Backend started (PID: $BACKEND_PID)"
echo ""

# Start frontend
echo "4️⃣ Starting frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..
echo "✅ Frontend started (PID: $FRONTEND_PID)"
echo ""

echo "🎉 All services started!"
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for interrupt
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker-compose down; echo ''; echo '🛑 All services stopped'; exit" INT
wait
