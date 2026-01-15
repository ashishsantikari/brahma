#!/bin/bash

# Debug version of the development script
echo "🔍 DEBUG MODE: My Personal Agents Development Setup"

# Navigate to repository root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
echo "📁 Repository root: $REPO_ROOT"
cd "$REPO_ROOT"

# Check for docker-compose.yml
DOCKER_COMPOSE_PATH="docker/docker-compose.yml"
if [ ! -f "$DOCKER_COMPOSE_PATH" ]; then
    echo "❌ docker-compose.yml not found at $REPO_ROOT/$DOCKER_COMPOSE_PATH"
    exit 1
fi

echo "✅ Found docker-compose.yml at: $REPO_ROOT/$DOCKER_COMPOSE_PATH"

# Check Docker
echo "🐳 Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"

# Check for LM Studio
echo "🔍 Checking for LM Studio..."
if curl -f http://localhost:1234/v1/models > /dev/null 2>&1; then
    echo "✅ LM Studio is available on http://localhost:1234"
else
    echo "⚠️  LM Studio not detected on http://localhost:1234"
    echo "   This is OK if you plan to use only Perplexity"
fi

# Create .env file if needed
ENV_FILE="docker/.env"
ENV_EXAMPLE="docker/.env.example"
if [ ! -f "$ENV_FILE" ]; then
    echo "📝 Creating .env file from template..."
    cp "$ENV_EXAMPLE" "$ENV_FILE"
    echo "⚠️  Please edit $ENV_FILE file with your configurations:"
    echo "   - PERPLEXITY_API_KEY (required for reasoning)"
    echo "   - LM Studio should be running on http://localhost:1234"
else
    echo "✅ $ENV_FILE file exists"
fi

echo "🚀 Starting Docker services..."
docker-compose -f "$DOCKER_COMPOSE_PATH" --env-file "$ENV_FILE" up --build -d

echo "⏳ Waiting 15 seconds for services to start..."
sleep 15

# Check service health
echo "🔍 Checking service health..."

# Check ChromaDB
if curl -f http://localhost:8001/api/v1/heartbeat > /dev/null 2>&1; then
    echo "✅ ChromaDB is healthy"
else
    echo "❌ ChromaDB is not responding"
fi

# Check Backend
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API is not responding"
    echo "   Waiting 10 more seconds..."
    sleep 10
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Backend API is now healthy"
    else
        echo "❌ Backend API still not responding"
    fi
fi

# Check Frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is healthy"
else
    echo "⏳ Frontend is starting (this may take a few minutes)..."
fi

echo ""
echo "🎉 Service Startup Summary:"
echo "📊 Dashboard:     http://localhost:3000"
echo "🔧 Backend API:   http://localhost:8000"
echo "📚 API Docs:      http://localhost:8000/docs"
echo "🗃️  ChromaDB:      http://localhost:8001"
echo "🤖 LLM Health:    http://localhost:8000/api/v1/llm/health"
echo ""
echo "📋 Debug Commands:"
echo "  docker-compose -f docker/docker-compose.yml logs backend     - View backend logs"
echo "  docker-compose -f docker/docker-compose.yml logs frontend    - View frontend logs"
echo "  docker-compose -f docker/docker-compose.yml logs chromadb    - View ChromaDB logs"
echo "  docker-compose -f docker/docker-compose.yml ps               - Show running services"
echo "  docker-compose -f docker/docker-compose.yml down            - Stop all services"
echo "  ./test-llm.sh                  - Test LLM providers"

echo ""
echo "🔧 If frontend failed to build:"
echo "  1. Check frontend logs: docker-compose -f docker/docker-compose.yml logs frontend"
echo "  2. Try rebuilding: docker-compose -f docker/docker-compose.yml up --build --force-recreate frontend"
echo "  3. Check Node.js compatibility with dependencies"