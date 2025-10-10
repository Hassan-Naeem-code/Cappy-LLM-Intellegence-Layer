#!/bin/bash
# � Cappy Environment Setup Script
# Creates your .env file - simple and secure!

set -e

echo "� Cappy Environment Setup"
echo "=========================="

# Check if .env already exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists!"
    read -p "Do you want to overwrite it? (y/N): " overwrite
    if [[ ! $overwrite =~ ^[Yy]$ ]]; then
        echo "✅ Keeping existing .env file"
        exit 0
    fi
fi

echo "📝 Creating .env file from template..."

# Create .env file with sensible defaults
cat > .env << 'EOF'
# 🔧 Cappy Configuration
# Edit these values as needed for your setup

# ================================
# 🚀 Basic Configuration
# ================================
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# ================================
# 🤖 AI Models
# ================================
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
EMBEDDING_MODEL=all-MiniLM-L6-v2
API_VERSION=2.0.0-simple

# ================================
# 🗄️ Database Connections
# ================================
QDRANT_HOST=localhost
QDRANT_PORT=6333
NEO4J_HOST=localhost
NEO4J_PORT=7687
REDIS_HOST=localhost
REDIS_PORT=6379
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=cappy

# 🔐 Database Credentials (CHANGE FOR PRODUCTION!)
POSTGRES_USER=cappy_user
POSTGRES_PASSWORD=cappy_password
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
REDIS_PASSWORD=

# ================================
# 🎛️ Application Settings
# ================================
DAILY_TOKEN_LIMIT=10000
MAX_TOKENS=2000
TEMPERATURE=0.7
UPDATE_FREQUENCY=100
RETRAIN_THRESHOLD=1000
CACHE_TTL=3600

# ================================
# 🔒 Security (CHANGE FOR PRODUCTION!)
# ================================
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
API_KEY=your-api-key-change-this-in-production

# ================================
# 🔑 External API Keys (Optional - uncomment if needed)
# ================================
# OPENAI_API_KEY=your_openai_key_here
# ANTHROPIC_API_KEY=your_anthropic_key_here
# HUGGINGFACE_API_KEY=your_hf_key_here

# ================================
# 📊 Monitoring
# ================================
PROMETHEUS_PORT=9090
GRAFANA_PASSWORD=admin123
EOF

echo "✅ .env file created successfully!"
echo ""
echo "� Next steps:"
echo "   1. Edit .env file with your preferred settings"
echo "   2. For production: Change the default passwords!"
echo "   3. Start services: docker-compose up -d"
echo ""
echo "� Security tip:"
echo "   The .env file is gitignored and won't be committed"

# Set secure permissions
chmod 600 .env
echo "✅ File permissions set securely (600)"