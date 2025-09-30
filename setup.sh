#!/bin/bash

# Cappy Development Setup Script
# This script sets up the development environment for Cappy

echo "🚀 Setting up Cappy - Intelligence Layer for LLM"
echo "================================================"

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "⚠️  This script is optimized for macOS. You may need to adjust commands for other systems."
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

if ! command_exists node; then
    echo "❌ Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi

if ! command_exists docker; then
    echo "❌ Docker is not installed. Please install Docker Desktop."
    exit 1
fi

echo "✅ Prerequisites check passed!"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please update it with your configuration."
fi

# Start databases with Docker
echo "🗄️ Starting databases with Docker..."
docker-compose up -d

echo "⏳ Waiting for databases to be ready..."
sleep 10

# Setup backend
echo "🐍 Setting up Python backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

echo "✅ Backend setup complete!"

# Setup frontend
echo "⚛️ Setting up Next.js frontend..."
cd ../frontend

# Install Node.js dependencies
npm install

echo "✅ Frontend setup complete!"

# Setup intelligence layer
echo "🧠 Setting up Intelligence Layer..."
cd ../intelligence-layer

# Install Python dependencies for intelligence layer
pip install -r requirements.txt 2>/dev/null || echo "Intelligence layer requirements will be installed with main backend"

echo "✅ Intelligence Layer setup complete!"

# Go back to root directory
cd ..

echo ""
echo "🎉 Cappy setup complete!"
echo ""
echo "📚 Next steps:"
echo "1. Update the .env file with your API keys and configuration"
echo "2. Start the backend: cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "3. Start the frontend: cd frontend && npm run dev"
echo "4. Visit http://localhost:3000 to see Cappy in action!"
echo ""
echo "🔧 Useful commands:"
echo "- View databases: docker-compose ps"
echo "- Stop databases: docker-compose down"
echo "- View logs: docker-compose logs -f"
echo ""
echo "📖 For more information, see the README.md file"