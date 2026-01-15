from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
import asyncio
import time
import aiohttp

from src.core.llm_providers import llm_manager
from src.database import db
from src.core.vector_store import VectorStore
from src.core.config import settings


async def check_database_health() -> Dict[str, Any]:
    """Check health of all databases"""
    health_result = {
        "sqlite": {"status": "unknown", "details": {}},
        "chromadb": {"status": "unknown", "details": {}},
    }

    # Check SQLite database
    try:
        start_time = time.time()
        # Test basic database connectivity
        candidates_count = len(await db.get_candidates())
        executions_count = len(await db.get_executions())
        response_time = time.time() - start_time

        health_result["sqlite"] = {
            "status": "healthy",
            "details": {
                "response_time": response_time,
                "candidates_count": candidates_count,
                "executions_count": executions_count,
                "message": "Database connection successful",
            },
        }
    except Exception as e:
        health_result["sqlite"] = {
            "status": "unhealthy",
            "details": {"error": str(e), "message": "Database connection failed"},
        }

    # Check ChromaDB
    try:
        start_time = time.time()
        # Test ChromaDB connectivity
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"http://{settings.chromadb_host}:{settings.chromadb_port}/api/v1/heartbeat",
                timeout=aiohttp.ClientTimeout(total=5),
            ) as response:
                if response.status == 200:
                    response_time = time.time() - start_time

                    # Try to get collection info
                    try:
                        vector_store = VectorStore()
                        if vector_store.available:
                            collections_info = "Vector store initialized successfully"
                        else:
                            # Try to get more details about why it's not available
                            try:
                                # This will trigger the ChromaDB connection
                                test_client = vector_store.client
                                collections_info = "Vector store client connected but marked unavailable"
                            except Exception as inner_e:
                                collections_info = (
                                    f"Vector store connection failed: {str(inner_e)}"
                                )
                    except Exception as ve:
                        collections_info = (
                            f"Vector store initialization error: {str(ve)}"
                        )

                    health_result["chromadb"] = {
                        "status": "healthy",
                        "details": {
                            "response_time": response_time,
                            "collections_status": collections_info,
                            "message": "ChromaDB connection successful",
                        },
                    }
                else:
                    health_result["chromadb"] = {
                        "status": "unhealthy",
                        "details": {
                            "status_code": response.status,
                            "message": "ChromaDB responded with error status",
                        },
                    }
    except Exception as e:
        health_result["chromadb"] = {
            "status": "unhealthy",
            "details": {"error": str(e), "message": "ChromaDB connection failed"},
        }

    return health_result


router = APIRouter()


@router.get("/health", response_model=Dict[str, Any])
async def llm_health_check():
    """Check health of all LLM providers with detailed model information"""
    try:
        health_status = await llm_manager.health_check_all()
        available_providers = llm_manager.get_available_providers()
        provider_info = llm_manager.get_provider_info()

        # Check database health
        database_health = await check_database_health()

        # Enhanced response with model-level details
        response = {
            "status": "healthy" if available_providers else "unhealthy",
            "available_providers": available_providers,
            "provider_health": health_status,
            "provider_details": provider_info,
            "database_health": database_health,
            "total_providers": len(provider_info),
            "healthy_providers": len(available_providers),
            "models": {},
            "summary": {
                "total_models": 0,
                "loaded_models": 0,
                "healthy_models": 0,
                "unhealthy_models": 0,
            },
            "recommendations": [],
        }

        # Aggregate model information from LM Studio if available
        if "lmstudio" in health_status and "detailed" in health_status["lmstudio"]:
            lmstudio_data = health_status["lmstudio"]["detailed"]
            response["models"] = lmstudio_data.get("models", {})
            response["summary"] = lmstudio_data.get("summary", {})
            response["recommendations"] = lmstudio_data.get("recommendations", [])
            response["lmstudio_status"] = lmstudio_data.get("server_status", "unknown")
            response["server_details"] = lmstudio_data.get("server_details", {})

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"LLM health check failed: {str(e)}"
        )


@router.get("/providers", response_model=Dict[str, Any])
async def get_providers():
    """Get information about all LLM providers"""
    try:
        return llm_manager.get_provider_info()
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to get provider info: {str(e)}"
        )


@router.post("/test")
async def test_generation(
    prompt: str = "Hello, world!", provider_name: Optional[str] = None
):
    """Test text generation with specified or default provider"""
    try:
        result = await llm_manager.generate_with_fallback(
            prompt=prompt,
            preferred_provider=provider_name,
            task_type="content_generation",
        )

        return {
            "success": True,
            "provider_used": result["provider"],
            "fallback_used": result["fallback_used"],
            "response": result["content"],
            "prompt": prompt,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation test failed: {str(e)}")


@router.post("/test-analysis")
async def test_analysis(
    resume_text: str = "Software Engineer with 5 years experience",
    job_description: str = "Looking for a Senior Software Engineer with Python and React experience",
):
    """Test resume-job compatibility analysis"""
    try:
        result = await llm_manager.analyze_with_fallback(
            resume_text=resume_text, job_description=job_description
        )

        return {
            "success": True,
            "provider_used": result["provider"],
            "fallback_used": result["fallback_used"],
            "analysis": result["analysis"],
            "resume_text": resume_text[:200] + "...",
            "job_description": job_description[:200] + "...",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis test failed: {str(e)}")


@router.get("/models", response_model=Dict[str, Any])
async def get_models():
    """Get detailed information about all available models"""
    try:
        result = {
            "lmstudio": {"available": False, "models": [], "loaded": []},
            "other_providers": {},
        }

        # Get LM Studio models if available
        lmstudio_provider = llm_manager.get_provider("lmstudio")
        if lmstudio_provider:
            try:
                detailed_models = await lmstudio_provider.get_detailed_models()
                loaded_models = await lmstudio_provider.get_loaded_models()

                result["lmstudio"] = {
                    "available": True,
                    "models": detailed_models,
                    "loaded": loaded_models,
                    "total_count": len(detailed_models),
                    "loaded_count": len(loaded_models),
                }
            except Exception as e:
                result["lmstudio"]["error"] = str(e)

        # Get info about other providers
        for name, provider in llm_manager.providers.items():
            if name != "lmstudio":
                try:
                    # Check if provider has get_available_models method
                    if hasattr(provider, "get_available_models"):
                        available_models = await provider.get_available_models()
                        result["other_providers"][name] = {
                            "available_models": available_models,
                            "capabilities": provider.get_capabilities(),
                        }
                    else:
                        result["other_providers"][name] = {
                            "available_models": ["No model listing available"],
                            "capabilities": provider.get_capabilities(),
                        }
                except Exception as e:
                    result["other_providers"][name] = {"error": str(e)}

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to get model info: {str(e)}"
        )


@router.post("/test-model")
async def test_model(model_id: str, prompt: str = "Hello, how are you?"):
    """Test a specific model's health and responsiveness"""
    try:
        lmstudio_provider = llm_manager.get_provider("lmstudio")
        if not lmstudio_provider:
            raise HTTPException(
                status_code=404, detail="LM Studio provider not available"
            )

        # Test the specific model
        test_result = await lmstudio_provider.test_individual_model(model_id)

        # Get additional model info
        model_capabilities = await lmstudio_provider.get_model_capabilities(model_id)
        model_state = await lmstudio_provider.check_model_state(model_id)

        return {
            "success": test_result["status"] == "healthy",
            "model_id": model_id,
            "test_result": test_result,
            "capabilities": model_capabilities,
            "state": model_state,
            "timestamp": time.time(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model test failed: {str(e)}")


@router.get("/model/{model_id}")
async def get_model_details(model_id: str):
    """Get detailed information about a specific model"""
    try:
        lmstudio_provider = llm_manager.get_provider("lmstudio")
        if not lmstudio_provider:
            raise HTTPException(
                status_code=404, detail="LM Studio provider not available"
            )

        # Get model details
        capabilities = await lmstudio_provider.get_model_capabilities(model_id)
        state = await lmstudio_provider.check_model_state(model_id)

        # Get model info from detailed models list
        detailed_models = await lmstudio_provider.get_detailed_models()
        model_info = None
        for model in detailed_models:
            if model.get("id") == model_id:
                model_info = model
                break

        if not model_info:
            raise HTTPException(status_code=404, detail=f"Model {model_id} not found")

        return {
            "model_id": model_id,
            "info": model_info,
            "state": state,
            "capabilities": capabilities,
            "is_loaded": state == "loaded",
            "is_available": state != "not-available",
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to get model details: {str(e)}"
        )
