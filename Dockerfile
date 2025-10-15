# Cappy Intelligence Layer - Production Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install additional production dependencies
RUN pip install --no-cache-dir \
    gunicorn==21.2.0 \
    opentelemetry-instrumentation-fastapi==0.41b0 \
    opentelemetry-exporter-prometheus==1.12.0rc1

# Copy intelligence layer (complete ML/DL system including 3-bot layer)
COPY intelligence-layer/ ./intelligence-layer/

# Copy backend application files
COPY backend/ ./backend/

# Copy simple API (fallback)
COPY simple_api.py .

# Create default environment file (can be overridden at runtime)
RUN echo '# Default Cappy Configuration' > /app/.env && \
    echo 'ENVIRONMENT=production' >> /app/.env && \
    echo 'DEBUG=false' >> /app/.env && \
    echo 'OLLAMA_BASE_URL=http://cappy-ollama:11434' >> /app/.env && \
    echo 'QDRANT_HOST=cappy-qdrant' >> /app/.env && \
    echo 'REDIS_HOST=cappy-redis' >> /app/.env && \
    echo 'NEO4J_HOST=cappy-neo4j' >> /app/.env && \
    echo 'POSTGRES_HOST=cappy-postgres' >> /app/.env

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash cappy
RUN chown -R cappy:cappy /app
USER cappy

# Create necessary directories
RUN mkdir -p /app/data /app/logs

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Expose ports
EXPOSE 8001 9090

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# Start command (use backend with 3-bot layer)
WORKDIR /app
CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8001"]