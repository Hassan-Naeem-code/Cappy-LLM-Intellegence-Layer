#!/bin/bash

# Cappy with 3-Bot Layer - Docker Startup Script
# This script automates the Docker setup process

set -e  # Exit on error

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║     🐳 Cappy Docker Setup - With 3-Bot Layer! 🤖           ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Check if Docker is running
echo "Checking Docker status..."
if ! docker info >/dev/null 2>&1; then
    print_error "Docker is not running!"
    print_info "Please start Docker Desktop and try again."
    exit 1
fi
print_status "Docker is running"
echo ""

# Check if Ollama model exists
echo "Checking Ollama setup..."
if docker ps --format '{{.Names}}' | grep -q "cappy-ollama"; then
    if docker exec cappy-ollama ollama list 2>/dev/null | grep -q "llama3.2:3b"; then
        print_status "Ollama model already downloaded"
        SKIP_MODEL_DOWNLOAD=true
    else
        print_warning "Ollama running but model not found"
        SKIP_MODEL_DOWNLOAD=false
    fi
else
    print_info "First time setup - need to download Ollama model"
    SKIP_MODEL_DOWNLOAD=false
fi
echo ""

# Start Ollama if needed and download model
if [ "$SKIP_MODEL_DOWNLOAD" = false ]; then
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║  STEP 1: Download Ollama Model (First Time Only)             ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo ""
    
    print_info "Starting Ollama service..."
    docker-compose up -d ollama
    
    print_info "Waiting for Ollama to be ready (15 seconds)..."
    sleep 15
    
    print_info "Downloading llama3.2:3b model (~2GB, takes 5-10 minutes)..."
    print_warning "This is a one-time download. Please be patient!"
    echo ""
    
    if docker exec cappy-ollama ollama pull llama3.2:3b; then
        print_status "Model downloaded successfully!"
        echo ""
        
        print_info "Verifying model..."
        docker exec cappy-ollama ollama list
        echo ""
    else
        print_error "Failed to download model"
        exit 1
    fi
fi

# Start all services
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  STEP 2: Starting All Services                                ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

print_info "Starting all services (12 containers)..."
echo ""

docker-compose up -d

echo ""
print_status "All services started!"
echo ""

# Wait for services to be ready
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  STEP 3: Waiting for Services to Initialize                   ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

print_info "Waiting for API to be ready (30 seconds)..."
print_warning "The 3-bot layer and intelligence layer are initializing..."
echo ""

for i in {1..30}; do
    if curl -s http://localhost:8001/health >/dev/null 2>&1; then
        print_status "API is ready!"
        break
    fi
    echo -n "."
    sleep 1
done
echo ""
echo ""

# Check service status
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  Service Status                                                ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

docker-compose ps

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  Testing the 3-Bot Layer                                       ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Test 1: Health check
print_info "Test 1: Health check..."
if curl -s http://localhost:8001/health | grep -q "healthy"; then
    print_status "Health check passed"
else
    print_error "Health check failed"
fi
echo ""

# Test 2: Simple query (ChatBot should handle this)
print_info "Test 2: Testing ChatBot with greeting..."
RESPONSE=$(curl -s -X POST http://localhost:8001/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}')

if echo "$RESPONSE" | grep -q "ChatBot"; then
    print_status "ChatBot routing successful!"
    echo "   Response: $(echo $RESPONSE | jq -r '.message' 2>/dev/null | head -c 50)..."
else
    print_warning "ChatBot response received (routing info may vary)"
fi
echo ""

# Test 3: Get statistics
print_info "Test 3: Fetching bot statistics..."
if curl -s http://localhost:8001/api/stats >/dev/null 2>&1; then
    print_status "Statistics endpoint working"
else
    print_error "Statistics endpoint failed"
fi
echo ""

# Display access information
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  🎉 Setup Complete! Access Your Services:                     ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

echo "🌐 API (with 3-Bot Layer):"
echo "   • API Endpoint:    http://localhost:8001"
echo "   • API Docs:        http://localhost:8001/docs"
echo "   • Health Check:    http://localhost:8001/health"
echo "   • Statistics:      http://localhost:8001/api/stats"
echo ""

echo "📊 Monitoring:"
echo "   • Grafana:         http://localhost:3000 (admin/admin123)"
echo "   • Prometheus:      http://localhost:9091"
echo ""

echo "🗄️ Databases:"
echo "   • Neo4j Browser:   http://localhost:7474 (neo4j/password)"
echo "   • Qdrant:          http://localhost:6333"
echo ""

echo "🤖 3-Bot Layer:"
echo "   ✓ TechnicalBot     - Code, debugging, APIs"
echo "   ✓ ChatBot          - Greetings, casual conversation"
echo "   ✓ AnalystBot       - Analysis, research, reasoning"
echo ""

echo "📚 Quick Commands:"
echo "   • View logs:       docker-compose logs -f cappy-api"
echo "   • Stop services:   docker-compose down"
echo "   • Restart API:     docker-compose restart cappy-api"
echo "   • Check status:    docker-compose ps"
echo ""

echo "🧪 Test the Bot Layer:"
echo ""
echo "   # Greeting (ChatBot)"
echo "   curl -X POST http://localhost:8001/api/chat/message \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\": \"Hello!\"}' | jq"
echo ""
echo "   # Technical (TechBot)"
echo "   curl -X POST http://localhost:8001/api/chat/message \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\": \"How to implement quicksort?\"}' | jq"
echo ""
echo "   # Analytical (AnalystBot)"
echo "   curl -X POST http://localhost:8001/api/chat/message \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\": \"Compare ML vs DL\"}' | jq"
echo ""

echo "═══════════════════════════════════════════════════════════════"
echo ""
print_status "Cappy with 3-Bot Layer is running!"
print_info "See DOCKER_GUIDE.md for more details"
echo ""
