# My Personal Agents

A comprehensive AI-powered platform for automated resume building and job application management.

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- **LM Studio** running locally (for tool calling and content generation)
- **Perplexity API key** (for complex reasoning and analysis)

### Development Setup

1. **Clone and navigate to the project:**
   ```bash
   cd my-personal-agents/docker
   ```

2. **Configure environment:**
    ```bash
    cp .env.example .env
    # Edit .env with your LLM provider configurations
    ```
    
3. **Start LM Studio (if not already running):**
    - Download and install [LM Studio](https://lmstudio.ai/)
    - Start LM Studio and load your preferred models
    - Default: http://localhost:1234
    
4. **Configure Perplexity API key:**
    - Get API key from [Perplexity](https://perplexity.ai/)
    - Add PERPLEXITY_API_KEY to your .env file

5. **Start development environment:**
    ```bash
    ./scripts/docker-dev.sh
    ```

6. **Access the application:**
    - 📊 Dashboard: http://localhost:3000
    - 🔧 Backend API: http://localhost:8000
    - 📚 API Docs: http://localhost:8000/docs
    - 🗃️ ChromaDB: http://localhost:8001
    - 🤖 LLM Health: http://localhost:8000/api/v1/llm/health

## 📋 Architecture

### Backend (FastAPI + Python)
- **Agents Framework**: LangChain + CrewAI for multi-agent coordination
- **Vector Database**: ChromaDB for candidate experience storage
- **Resume Generation**: LaTeX processing with ATS-friendly templates
- **LLM Integration**: 
  - **LM Studio**: Local models for content generation and tool calling
  - **Perplexity**: Cloud models for complex reasoning and analysis
  - **Provider Manager**: Automatic fallback and routing between providers

### Frontend (React + Vite)
- **UI Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS with custom design system
- **State Management**: React Query for server state, Zustand for client state
- **Build Tool**: Vite for fast development and optimized production builds

### Docker Services
- **Backend API**: FastAPI on Uvicorn (port 8000)
- **Frontend**: React app served by Nginx (port 3000)
- **ChromaDB**: Vector database (port 8001)
- **Network**: Docker bridge network for inter-service communication

## 🤖 Agents

### Resume Builder Agent
- **Input**: Job description and candidate profile
- **Process**: RAG-based experience retrieval → LLM content generation → LaTeX rendering → Quality judgment
- **Output**: ATS-friendly PDF resume with quality score

### Job Applier Agent
- **Input**: Job URL and candidate information
- **Process**: Browser automation → Form filling → Resume upload → Progress tracking
- **Output**: Application status and execution history

## 🔄 Development Workflow

### Project Structure
```
my-personal-agents/
├── backend/                 # Python FastAPI application
│   ├── src/
│   │   ├── agents/         # Agent implementations
│   │   ├── core/           # Core services (vector store, config)
│   │   ├── models/         # Pydantic models
│   │   ├── api/            # API routes
│   │   └── utils/          # Utility functions
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom React hooks
│   │   ├── services/       # API services
│   │   └── types/          # TypeScript types
├── shared/                 # Shared types and schemas
├── docker/                 # Docker configuration
├── scripts/               # Development and deployment scripts
└── docs/                  # Documentation
```

### Environment Variables
```bash
# LM Studio (Local LLM)
LMSTUDIO_BASE_URL=http://localhost:1234
LMSTUDIO_API_KEY=  # Usually not needed for local

# Perplexity (Cloud LLM)
PERPLEXITY_API_KEY=your_perplexity_api_key

# Provider Routing
DEFAULT_CONTENT_GENERATOR=lmstudio
DEFAULT_REASONING_PROVIDER=perplexity
DEFAULT_ANALYSIS_PROVIDER=perplexity

# Application
ENVIRONMENT=development
DEBUG=true
CORS_ORIGINS=http://localhost:3000
```

## 🛠️ Commands

### Development
```bash
# Start all services
./scripts/docker-dev.sh

# View logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs chromadb

# Stop services
docker-compose down

# Restart specific service
docker-compose restart backend

# Test LLM provider integration
./scripts/test-llm.sh
```

### Production
```bash
# Deploy to production
./scripts/docker-prod.sh

# View production logs
docker-compose -f docker-compose.prod.yml logs -f

# Update production
git pull
./scripts/docker-prod.sh
```

## 📊 Monitoring

### Health Checks
- **Backend**: `GET /health`
- **ChromaDB**: `GET /api/v1/heartbeat`
- **LLM Providers**: `GET /api/v1/llm/health`

### Real-time Updates
- WebSocket connections for execution status
- Progress tracking with live updates
- Error notifications and retry logic

### Performance Metrics
- Success rates and execution times
- Resource usage monitoring
- Error tracking and analytics

## 🔧 Configuration

### Agent Settings
- Timeout configurations
- Retry policies
- Quality thresholds
- Rate limiting

### LLM Provider Configuration
- **LM Studio**: Local model selection and settings
- **Perplexity**: API key and model configuration
- **Provider Routing**: Automatic fallback and task-based selection
- **Extensibility**: Easy addition of new providers

### Vector Database
- Embedding models
- Collection configurations
- Search parameters
- Indexing strategies

### Frontend
- API endpoints
- WebSocket connections
- UI themes and components
- Responsive design

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- Check the API docs at `http://localhost:8000/docs`
- View logs with `docker-compose logs`
- Check service health with provided endpoints
- Review configuration in `.env` file