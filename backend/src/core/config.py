from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    # Application
    app_name: str = "My Personal Agents"
    environment: str = "development"
    debug: bool = True

    # API
    api_v1_prefix: str = "/api/v1"

    # CORS
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://frontend:80",
        "http://localhost:8000",
    ]

    # ChromaDB
    chromadb_host: str = "chromadb"
    chromadb_port: int = 8000

    # LM Studio (local LLM)
    lmstudio_base_url: str = "http://localhost:1234"
    lmstudio_api_key: Optional[str] = None
    lmstudio_model: str = "local-model"

    # Perplexity (cloud LLM)
    perplexity_api_key: str
    perplexity_model: str = "sonar-pro"

    # Provider defaults and routing
    default_content_generator: str = "lmstudio"
    default_reasoning_provider: str = "perplexity"
    default_tool_provider: str = "lmstudio"
    default_analysis_provider: str = "perplexity"

    # Fallback configuration
    enable_provider_fallback: bool = True
    max_fallback_attempts: int = 3

    # Database (future)
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "my_agents"
    postgres_user: str = "my_agents_user"
    postgres_password: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
