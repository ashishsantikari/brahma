#!/bin/bash

# Development startup script for My Personal Agents
echo "🚀 Starting My Personal Agents Development Environment..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Navigate to repository root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

# Check if docker-compose.yml exists
DOCKER_COMPOSE_PATH="docker/docker-compose.yml"
if [ ! -f "$DOCKER_COMPOSE_PATH" ]; then
    echo "❌ docker-compose.yml not found at $REPO_ROOT/$DOCKER_COMPOSE_PATH"
    echo "   Current directory: $REPO_ROOT"
    exit 1
fi

echo "📁 Running from repository root: $REPO_ROOT"

# Check for LM Studio availability
echo "🔍 Checking for LM Studio..."
if curl -f http://localhost:1234/v1/models > /dev/null 2>&1; then
    echo "✅ LM Studio is available on http://localhost:1234"
else
    echo "⚠️  LM Studio not detected on http://localhost:1234"
    echo "   Please start LM Studio or update LMSTUDIO_BASE_URL in .env"
fi

# Create .env file if it doesn't exist
ENV_FILE="docker/.env"
ENV_EXAMPLE="docker/.env.example"
if [ ! -f "$ENV_FILE" ]; then
    echo "📝 Creating .env file from template..."
    cp "$ENV_EXAMPLE" "$ENV_FILE"
    echo "⚠️  Please update $ENV_FILE file with your LLM provider configurations:"
    echo "   - PERPLEXITY_API_KEY (required for reasoning)"
    echo "   - LM Studio should be running locally on http://localhost:1234"
fi

# Start services
echo "🐳 Starting Docker services..."
docker-compose -f "$DOCKER_COMPOSE_PATH" --env-file "$ENV_FILE" up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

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
    echo "⏳ Frontend is starting (may take a few more seconds)..."
fi

echo ""
echo "🎉 Services are starting up!"
echo ""
echo "📊 Dashboard:       http://localhost:3000"
echo "🔧 Backend API:     http://localhost:8000"
echo "📚 API Docs:        http://localhost:8000/docs"
echo "🗃️  ChromaDB:        http://localhost:8001"
echo "🤖 LLM Health:      http://localhost:8000/api/v1/llm/health"
echo ""
echo "🤝 LLM Provider Setup:"
echo "   - LM Studio should be running on http://localhost:1234"
echo "   - Perplexity API key should be configured in .env"
echo ""
echo "📋 Useful commands:"
echo "  docker-compose -f docker/docker-compose.yml logs backend         - View backend logs"
echo "  docker-compose -f docker/docker-compose.yml logs frontend        - View frontend logs"
echo "  docker-compose -f docker/docker-compose.yml logs chromadb       - View ChromaDB logs"
echo "  curl http://localhost:8000/api/v1/llm/health - Check LLM provider health"
echo "  docker-compose -f docker/docker-compose.yml down               - Stop all services"
echo "  docker-compose -f docker/docker-compose.yml restart service      - Restart specific service"