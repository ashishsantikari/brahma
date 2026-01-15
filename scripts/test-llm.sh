#!/bin/bash

# LLM Provider Test Script for My Personal Agents

# Navigate to repository root for consistency
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

echo "🧪 Testing LLM Provider Integration..."

# Wait for backend to be ready
echo "⏳ Waiting for backend API..."
while ! curl -f http://localhost:8000/health > /dev/null 2>&1; do
    echo "   Waiting for backend..."
    sleep 2
done

echo "✅ Backend is ready!"

# Test 1: Check LLM provider health
echo ""
echo "🔍 Test 1: Checking LLM Provider Health..."
health_response=$(curl -s http://localhost:8000/api/v1/llm/health)

if [ $? -eq 0 ]; then
    echo "✅ LLM health check successful"
    echo "   Response: $(echo $health_response | jq -r '.status // "unknown"')"
    
    # Check available providers
    available_providers=$(echo $health_response | jq -r '.available_providers[] // empty')
    if [ "$available_providers" != "empty" ]; then
        echo "   Available providers: $available_providers"
    fi
else
    echo "❌ LLM health check failed"
    exit 1
fi

# Test 2: Test text generation
echo ""
echo "📝 Test 2: Testing Text Generation..."
generation_response=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -d '{"prompt": "Hello, my name is John. What is 2+2?", "provider_name": null}' \
    http://localhost:8000/api/v1/llm/test)

if [ $? -eq 0 ]; then
    echo "✅ Text generation test successful"
    echo "   Provider used: $(echo $generation_response | jq -r '.provider // "unknown"')"
    echo "   Fallback used: $(echo $generation_response | jq -r '.fallback_used // "unknown"')"
    echo "   Response: $(echo $generation_response | jq -r '.response // "no response"' | head -c 50)..."
else
    echo "❌ Text generation test failed"
fi

# Test 3: Test resume analysis
echo ""
echo "📋 Test 3: Testing Resume Analysis..."
analysis_response=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -d '{
        "resume_text": "Software Engineer with 5 years of experience in Python and JavaScript",
        "job_description": "Looking for a Senior Software Engineer with Python and React experience"
    }' \
    http://localhost:8000/api/v1/llm/test-analysis)

if [ $? -eq 0 ]; then
    echo "✅ Resume analysis test successful"
    echo "   Provider used: $(echo $analysis_response | jq -r '.provider // "unknown"')"
    echo "   Overall score: $(echo $analysis_response | jq -r '.analysis.overall_score // "no score"')"
else
    echo "❌ Resume analysis test failed"
fi

# Test 4: Test provider information
echo ""
echo "ℹ️ Test 4: Getting Provider Information..."
providers_response=$(curl -s http://localhost:8000/api/v1/llm/providers)

if [ $? -eq 0 ]; then
    echo "✅ Provider information retrieved successfully"
    echo "   Total providers: $(echo $providers_response | jq 'keys | length')"
    
    # Show provider details
    for provider in $(echo $providers_response | jq -r 'keys[]'); do
        echo "   - $provider: $(echo $providers_response | jq -r ".${provider}.is_available // "unknown"")"
    done
else
    echo "❌ Provider information test failed"
fi

echo ""
echo "🎉 LLM Provider Testing Complete!"
echo ""
echo "📊 Available endpoints:"
echo "   Health:      http://localhost:8000/api/v1/llm/health"
echo "   Providers:   http://localhost:8000/api/v1/llm/providers"
echo "   Test:        http://localhost:8000/api/v1/llm/test"
echo "   Analysis:    http://localhost:8000/api/v1/llm/test-analysis"
echo ""
echo "💡 If any test failed, check:"
echo "   - LM Studio is running on http://localhost:1234"
echo "   - PERPLEXITY_API_KEY is set in .env"
echo "   - Backend logs: docker-compose logs backend"