#!/bin/bash

# Production deployment script for My Personal Agents
echo "🚀 Deploying My Personal Agents to Production..."

# Navigate to repository root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

# Check if production compose file exists
DOCKER_COMPOSE_PROD_PATH="docker/docker-compose.prod.yml"
if [ ! -f "$DOCKER_COMPOSE_PROD_PATH" ]; then
    echo "❌ docker-compose.prod.yml not found at $REPO_ROOT/$DOCKER_COMPOSE_PROD_PATH"
    echo "   Current directory: $REPO_ROOT"
    exit 1
fi

# Check for production .env file
ENV_FILE="docker/.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ $ENV_FILE file not found. Please configure production variables."
    exit 1
fi

# Stop existing services
echo "🛑 Stopping existing services..."
docker-compose -f docker/docker-compose.yml down
docker-compose -f "$DOCKER_COMPOSE_PROD_PATH" down

# Pull latest images (optional)
echo "📥 Pulling latest base images..."
docker pull nginx:alpine
docker pull chromadb/chroma:latest
docker pull python:3.11-slim
docker pull node:18-alpine

# Build and start production services
echo "🐳 Building and starting production services..."
docker-compose -f "$DOCKER_COMPOSE_PROD_PATH" --env-file "$ENV_FILE" up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 15

# Check service health
echo "🔍 Checking service health..."

# Check ChromaDB
if curl -f http://localhost:8001/api/v1/heartbeat > /dev/null 2>&1; then
    echo "✅ ChromaDB is healthy"
else
    echo "❌ ChromaDB is not responding"
fi

# Check Backend API
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API is not responding"
fi

# Check Frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is healthy"
else
    echo "⏳ Frontend is starting..."
fi

echo ""
echo "🎉 Production deployment complete!"
echo ""
echo "📊 Application:   http://localhost:3000"
echo "🔧 API:          http://localhost:8000"
echo "📚 API Docs:     http://localhost:8000/docs"
echo "🗃️  ChromaDB:     http://localhost:8001"
echo ""
echo "📋 Monitoring commands:"
echo "  docker-compose -f docker/docker-compose.prod.yml logs -f"
echo "  docker-compose -f docker/docker-compose.prod.yml ps"
echo "  docker-compose -f docker/docker-compose.prod.yml restart service"