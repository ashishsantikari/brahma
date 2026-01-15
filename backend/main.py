from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_redoc_html
import uvicorn

from src.core.config import settings
from src.api.routes import agents, executions, candidates, llm


def create_app() -> FastAPI:
    tags_metadata = [
        {
            "name": "agents",
            "description": "Agent orchestration endpoints (start, status, list).",
        },
        {
            "name": "executions",
            "description": "Execution lifecycle and progress endpoints.",
        },
        {"name": "candidates", "description": "Candidate and profile management."},
        {"name": "llm", "description": "LLM provider health and test endpoints."},
    ]

    app = FastAPI(
        title=settings.app_name,
        description="Backend API for agents, LLM providers, and resume-generation flows.",
        environment=settings.environment,
        debug=settings.debug,
        version="1.0.0",
        openapi_tags=tags_metadata,
        docs_url="/docs",
        redoc_url=None,  # Disable default Redoc
        openapi_url="/openapi.json",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(
        agents.router, prefix=f"{settings.api_v1_prefix}/agents", tags=["agents"]
    )
    app.include_router(
        executions.router,
        prefix=f"{settings.api_v1_prefix}/executions",
        tags=["executions"],
    )
    app.include_router(
        candidates.router,
        prefix=f"{settings.api_v1_prefix}/candidates",
        tags=["candidates"],
    )
    app.include_router(llm.router, prefix=f"{settings.api_v1_prefix}/llm", tags=["llm"])

    # Health check
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "my-personal-agents"}

    # Custom Redoc with working CDN URL
    @app.get("/redoc", include_in_schema=False)
    async def redoc_html():
        return get_redoc_html(
            openapi_url=app.openapi_url,
            title=app.title + " - ReDoc",
            redoc_js_url="https://cdn.jsdelivr.net/npm/redoc@latest/bundles/redoc.standalone.js",
        )

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development",
    )
