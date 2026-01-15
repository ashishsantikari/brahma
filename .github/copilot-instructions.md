## Purpose

This file gives AI coding agents the minimal, actionable knowledge to be productive in this repository: high-level architecture, key entry points, developer workflows, integration points, and project-specific conventions.

**Big Picture**
- **Backend (API + agents):** FastAPI app served from [backend/main.py](backend/main.py). Agents live under [backend/src/agents](backend/src/agents) and implement `BaseAgent` ([backend/src/agents/base_agent.py](backend/src/agents/base_agent.py)).
- **LLM Providers & Routing:** Provider implementations and manager are in [backend/src/core/llm_providers](backend/src/core/llm_providers). The manager `llm_manager` implements fallback and task routing ([backend/src/core/llm_providers/manager.py](backend/src/core/llm_providers/manager.py)).
- **Vector DB:** ChromaDB client and collection names live in [backend/src/core/vector_store.py](backend/src/core/vector_store.py). Collections: `candidate_experiences`, `candidate_skills`, `candidate_projects`.
- **Resume rendering:** LaTeX template and processor in [backend/src/agents/resume_builder/templates/resume.tex](backend/src/agents/resume_builder/templates/resume.tex) and [backend/src/utils/latex_processor.py](backend/src/utils/latex_processor.py).
- **Frontend:** React + Vite in the `frontend/` folder; dev server served by Docker in `docker-dev` script.

**Key workflows & commands**
- Start all dev services (recommended): run `./scripts/docker-dev.sh` from repository root. This composes backend, frontend, and ChromaDB.
- Run backend locally (fast feedback): `python main.py` or `uvicorn main:app --reload` from [backend](backend).
- Test LLM connectivity: `./scripts/test-llm.sh` (calls endpoints that use `llm_manager`).
- Init environment for local dev: copy `.env.example` to `.env` and populate `PERPLEXITY_API_KEY` and `LMSTUDIO_BASE_URL` if needed; configuration is read by [backend/src/core/config.py](backend/src/core/config.py).

**Project-specific conventions**
- Agents must inherit from `BaseAgent` and implement `async execute(self, execution_id, input_data)`; long-running work should call `self._update_execution_progress(...)` to report progress.
- Use `llm_manager.generate_with_fallback(...)` or `analyze_with_fallback(...)` for all LLM calls so the provider routing + fallback logic is applied (examples: [backend/src/agents/resume_builder/agent.py](backend/src/agents/resume_builder/agent.py)).
- Vector store is synchronous to the agent API but uses async method signatures; use `VectorStore.search_candidate_data(...)` and the existing collection keys to remain compatible.
- LaTeX rendering expects `pdflatex` available in the runtime (see [backend/src/utils/latex_processor.py](backend/src/utils/latex_processor.py)). When running inside Docker the image must include TeX tools.

**Extending the system**
- Add a new agent: create a folder under [backend/src/agents](backend/src/agents) and subclass `BaseAgent`. Register agent routes via the router patterns in [backend/main.py](backend/main.py) or existing route files under [backend/src/api/routes](backend/src/api/routes).
- Add a new LLM provider: implement `LLMProvider` in [backend/src/core/llm_providers/base.py](backend/src/core/llm_providers/base.py) and register it in [backend/src/core/llm_providers/manager.py]. Follow existing providers (`lmstudio.py`, `perplexity.py`) for capability flags: `supports_tools`, `analyze_compatibility`, etc.
- Vector/ingest changes: update [backend/src/core/vector_store.py](backend/src/core/vector_store.py); collection names are relied on by agents.

**Debugging tips**
- LLM health and provider info endpoints: `GET /api/v1/llm/health` and `GET /api/v1/llm/providers` (see [backend/src/api/routes/llm.py](backend/src/api/routes/llm.py)). Use these to quickly see available providers and their status.
- If resumes fail to compile, check container/host for `pdflatex` and inspect LaTeX output captured by `pdflatex` in [backend/src/utils/latex_processor.py](backend/src/utils/latex_processor.py).
- When ChromaDB queries return empty results, confirm `chromadb` service is healthy at the port set in [backend/src/core/config.py](backend/src/core/config.py) and that collections exist (VectorStore creates them on init).

**Files to inspect first (fast path for onboarding)**
- [backend/main.py](backend/main.py) — app entry and routers
- [backend/src/agents/base_agent.py](backend/src/agents/base_agent.py) — agent lifecycle
- [backend/src/agents/resume_builder/agent.py](backend/src/agents/resume_builder/agent.py) — concrete agent example and patterns
- [backend/src/core/llm_providers/manager.py](backend/src/core/llm_providers/manager.py) — provider routing/fallback
- [backend/src/core/vector_store.py](backend/src/core/vector_store.py) — ChromaDB usage
- [backend/src/utils/latex_processor.py](backend/src/utils/latex_processor.py) — resume PDF generation

If anything in this document is unclear or you want more examples (e.g., how to add provider unit tests, CI hooks, Dockerfile changes for TeX), tell me which area to expand and I'll iterate.
