#!/bin/bash

# Cappy Quick Setup Script
# This script gets Cappy running in 5 minutes

echo "🚀 Setting up Cappy - Intelligence Layer for LLM"
echo "================================================"
echo ""
echo "🎯 This will get Cappy running with the Simple API (recommended for most users)"
echo "   For advanced features, see SETUP_GUIDE.md"
echo ""

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "✅ Detected macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "✅ Detected Linux"
else
    echo "⚠️  This script is optimized for macOS/Linux. You may need to adjust commands for other systems."
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command_exists docker; then
    echo "❌ Docker is not installed. Please install Docker Desktop first."
    echo "   Download from: https://www.docker.com/products/docker-desktop"
    exit 1
fi

if ! command_exists node; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    echo "   Download from: https://nodejs.org/"
    exit 1
fi

echo "✅ Prerequisites check passed!"

# Start all services with Docker (includes Simple API)
echo "� Starting all Cappy services..."
docker-compose up -d

echo "⏳ Waiting for services to initialize (30 seconds)..."
sleep 30

# Test if API is working
echo "🧪 Testing API..."
if curl -s http://localhost:8001/health > /dev/null; then
    echo "✅ API is running successfully!"
else
    echo "⚠️  API might still be starting up. You can test later with: curl http://localhost:8001/health"
fi

# Setup frontend
echo "⚛️ Setting up Next.js frontend..."
cd frontend

# Install Node.js dependencies
npm install

echo "✅ Frontend setup complete!"

# Go back to root directory
cd ..

echo ""
echo "🎉 Cappy setup complete!"
echo ""
echo "� Quick Start:"
echo "1. Start the frontend: cd frontend && npm run dev"
echo "2. Visit http://localhost:3001 to chat with Cappy!"
echo "3. Test the API: curl http://localhost:8001/health"
echo ""
echo "🎛️ What's Running:"
echo "- Chat API: http://localhost:8001"
echo "- Frontend: http://localhost:3001 (after npm run dev)"
echo "- Ollama LLM: http://localhost:11434"
echo "- Monitoring: http://localhost:3000"
echo ""
echo "🔧 Useful commands:"
echo "- View services: docker-compose ps"
echo "- Stop all services: docker-compose down"
echo "- View API logs: docker-compose logs -f cappy-api"
echo "- Restart API: docker-compose restart cappy-api"
echo ""
echo "📖 For advanced setup (Intelligence Layer), see README.md"
echo ""
echo "🆘 Having issues? Check README.md or TROUBLESHOOTING.md for help!"