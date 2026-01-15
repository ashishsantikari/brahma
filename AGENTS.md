# AGENTS.md

## Development Commands

### Backend (FastAPI + Python)
```bash
# Start backend locally (fast feedback)
cd backend && python main.py
# OR with hot reload
cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Full development stack (recommended)
./scripts/docker-dev.sh    # Can be run from any directory

# LLM provider testing
./scripts/test-llm.sh      # Can be run from any directory

# Environment setup
cp docker/.env.example docker/.env
# Edit .env with PERPLEXITY_API_KEY and LMSTUDIO_BASE_URL
```

### Frontend (React + TypeScript)
```bash
cd frontend
npm run dev        # Development server
npm run build      # Production build (includes TypeScript compilation)
npm run preview    # Preview production build
npm run lint       # ESLint with TypeScript rules
```

### Testing
- **Backend**: No formal test framework currently - use `./scripts/test-llm.sh` for integration testing
- **Frontend**: Use `npm run lint` for code quality checks
- **Manual testing**: API docs at http://localhost:8000/docs
- **LM Studio Health**: Enhanced health checking with individual model validation
  ```bash
  curl http://localhost:8000/api/v1/llm/health    # Comprehensive health check
  curl http://localhost:8000/api/v1/llm/models    # Model inventory
  curl -X POST "http://localhost:8000/api/v1/llm/test-model?model_id=MODEL_ID"  # Test specific model
  curl http://localhost:8000/api/v1/llm/model/MODEL_ID  # Model details
  ```

### Docker Services
```bash
# Development (with hot reload)
./scripts/docker-dev.sh    # Can be run from any directory

# Production deployment
./scripts/docker-prod.sh   # Can be run from any directory

# Service management (from repository root)
docker-compose -f docker/docker-compose.yml logs backend
docker-compose -f docker/docker-compose.yml restart backend
docker-compose -f docker/docker-compose.yml down

# Service management (from scripts directory)
cd scripts && docker-compose -f ../docker/docker-compose.yml logs backend
```

## Code Style Guidelines

### Python (Backend)

#### Import Organization
```python
# Standard library imports first
import asyncio
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

# Third-party imports next
from fastapi import FastAPI
from pydantic import BaseModel

# Local imports last
from src.core.config import settings
from src.models.execution import Execution
```

#### Type Annotations
- All functions must have type hints for parameters and return values
- Use `Dict[str, Any]` for generic data structures
- Prefer `Optional[T]` over nullable types
- Use `List[T]` instead of `list[T]` for compatibility

```python
async def execute(
    self, execution_id: str, input_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Execute the agent's main logic"""
    pass
```

#### Naming Conventions
- **Classes**: `PascalCase` (e.g., `ResumeBuilderAgent`, `BaseAgent`)
- **Functions/Variables**: `snake_case` (e.g., `execute_async`, `execution_id`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_TIMEOUT`)
- **Private methods**: Prefix with underscore (`_update_execution_status`)

#### Error Handling
```python
async def execute_async(self, execution_id: str, input_data: Dict[str, Any]):
    """Execute agent asynchronously with progress tracking"""
    try:
        # Update execution status to running
        await self._update_execution_status(execution_id, ExecutionStatus.RUNNING)
        
        # Execute the agent
        result = await self.execute(execution_id, input_data)
        
        # Update execution with results
        await self._update_execution_result(
            execution_id, result, ExecutionStatus.COMPLETED
        )
        
    except Exception as e:
        # Update execution with error
        await self._update_execution_error(
            execution_id, str(e), ExecutionStatus.FAILED
        )
```

#### Agent Implementation Pattern
All agents must inherit from `BaseAgent` and implement:
1. `async execute(self, execution_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]`
2. Progress reporting via `self._update_execution_progress(execution_id, progress)`
3. Error handling with status updates

```python
class ResumeBuilderAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.latex_processor = LaTeXProcessor(
            template_path=Path(__file__).parent / "templates" / "resume.tex"
        )
    
    async def execute(self, execution_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        await self._update_execution_progress(execution_id, 10.0)
        # Implementation...
```

#### LLM Provider Usage
Always use `llm_manager` for provider routing and fallback:
```python
from src.core.llm_providers import llm_manager

# For content generation
response = await llm_manager.generate_with_fallback(
    prompt=prompt,
    provider_name=None  # Use default routing
)

# For analysis tasks
analysis = await llm_manager.analyze_with_fallback(
    content=content,
    analysis_type="resume_analysis"
)
```

### TypeScript (Frontend)

#### Import Organization
```typescript
// React imports first
import React from 'react'

// Third-party libraries next
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

// Local imports last
import { ButtonProps } from './button'
import { Execution } from '../../types'
```

#### Component Patterns
Use functional components with TypeScript interfaces:
```typescript
export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'destructive' | 'outline' | 'secondary' | 'ghost' | 'link'
  size?: 'default' | 'sm' | 'lg' | 'icon'
}

export const Button: React.FC<ButtonProps> = ({ 
  children, 
  className = '', 
  variant = 'default', 
  size = 'default', 
  ...props 
}) => {
  const classes = cn(baseClasses, variantClasses[variant], sizeClasses[size], className)
  
  return (
    <button className={classes} {...props}>
      {children}
    </button>
  )
}
```

#### Naming Conventions
- **Components**: `PascalCase` (e.g., `Button`, `Dashboard`, `ExecutionsPage`)
- **Functions/Variables**: `camelCase` (e.g., `handleClick`, `executionId`)
- **Interfaces**: `PascalCase` with descriptive names (e.g., `ButtonProps`, `Execution`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `API_BASE_URL`)

#### Styling Conventions
```typescript
import { cn } from "@/lib/utils"

// Use cn() utility for conditional Tailwind classes
const className = cn(
  "base-classes",
  isActive && "active-classes",
  variant === "primary" && "primary-classes",
  className
)
```

## Project Structure

### Backend Architecture
```
backend/
├── main.py                 # FastAPI app entry point and router registration
├── src/
│   ├── agents/            # Agent implementations
│   │   ├── base_agent.py  # Base class for all agents
│   │   └── resume_builder/
│   ├── api/routes/        # FastAPI route handlers
│   ├── core/              # Core services (config, vector store, LLM providers)
│   ├── models/            # Pydantic models
│   └── utils/             # Utility functions (LaTeX processing, etc.)
└── requirements.txt       # Python dependencies
```

### Frontend Architecture
```
frontend/
├── src/
│   ├── components/        # React components
│   │   ├── ui/           # Reusable UI components
│   │   └── pages/        # Page-level components
│   ├── lib/              # Utility functions
│   └── types/            # TypeScript type definitions
├── package.json          # Dependencies and scripts
└── tsconfig.json         # TypeScript configuration
```

### Key Integration Points
- **LLM Provider Manager**: `backend/src/core/llm_providers/manager.py`
- **Vector Store**: `backend/src/core/vector_store.py` (ChromaDB collections)
- **LaTeX Processing**: `backend/src/utils/latex_processor.py`
- **Shared Types**: `shared/types.ts` (TypeScript interfaces)
- **Environment Config**: `backend/src/core/config.py`

## Development Workflow

### Agent Development
1. Create new agent folder under `backend/src/agents/`
2. Inherit from `BaseAgent` and implement `execute()` method
3. Use `llm_manager` for all LLM calls
4. Report progress with `_update_execution_progress()`
5. Register routes in `backend/main.py` or existing route files

### LLM Provider Development
1. Implement `LLMProvider` interface in `backend/src/core/llm_providers/base.py`
2. Add provider to manager in `backend/src/core/llm_providers/manager.py`
3. Set capability flags: `supports_tools`, `analyze_compatibility`, etc.
4. Test with `./scripts/test-llm.sh`

### Frontend Development
1. Follow existing component patterns in `frontend/src/components/`
2. Use shared types from `shared/types.ts`
3. Implement proper error handling and loading states
4. Run `npm run lint` before commits

### Environment Configuration
- Copy `.env.example` to `.env` in `docker/` directory
- Required: `PERPLEXITY_API_KEY` and `LMSTUDIO_BASE_URL`
- Optional: Provider defaults and CORS origins
- Configuration loaded via `backend/src/core/config.py`

### Health Checks
- Backend: `GET /health`
- LLM Providers: `GET /api/v1/llm/health` (Enhanced with individual model validation)
- ChromaDB: `GET /api/v1/heartbeat` (port 8001)
- API Docs: `http://localhost:8000/docs`

#### Enhanced LM Studio Health Monitoring
- **Model Discovery**: Automatic detection of all downloaded/loaded models
- **Individual Model Testing**: Health checks per loaded model
- **Performance Metrics**: Response times and token generation rates
- **Capability Detection**: Tool support, embedding capabilities, etc.
- **Detailed Status**: Loaded vs not-loaded vs not-available states

## Quality Assurance

### Code Quality
- **Backend**: No formal linter configured - follow PEP 8 manually
- **Frontend**: ESLint with TypeScript rules (`npm run lint`)
- **Type Safety**: Strict TypeScript enabled in frontend

### Testing Strategy
- Integration testing via `./scripts/test-llm.sh`
- Manual testing through API docs at `/docs`
- Health check endpoints for all services
- Real-time progress tracking for long-running operations

### Error Handling
- All agents implement try-catch with status updates
- Frontend components handle loading/error states
- LLM provider fallback automatically routes between providers
- Comprehensive logging through execution tracking