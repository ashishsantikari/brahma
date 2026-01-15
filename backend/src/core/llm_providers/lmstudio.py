from typing import Dict, Any, List, Optional
import asyncio
import time
import aiohttp
from openai import AsyncOpenAI

from .base import LLMProvider


class LMStudioProvider(LLMProvider):
    """LM Studio provider - OpenAI-compatible local model server"""

    def __init__(
        self,
        base_url: str = "http://localhost:1234",
        api_key: Optional[str] = None,
        **kwargs,
    ):
        super().__init__("lmstudio", kwargs)

        self.base_url = base_url.rstrip("/")
        self.api_key = (
            api_key or "not-required"
        )  # LM Studio usually doesn't need API key
        self.model = kwargs.get(
            "model", "local-model"
        )  # Let LM Studio handle model selection

        # Initialize OpenAI-compatible client
        self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)

        # LM Studio capabilities
        self.capabilities = {
            "supports_tools": True,  # Most LM Studio models support tool calling
            "supports_system_prompts": True,
            "supports_json_mode": False,  # Varies by model
            "max_tokens": kwargs.get("max_tokens", 2048),
            "context_window": kwargs.get("context_window", 4096),
        }

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> str:
        """Generate text using LM Studio"""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens or self.capabilities["max_tokens"],
                **kwargs,
            )

            return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"LM Studio generation failed: {str(e)}")

    async def generate_with_tools(
        self,
        prompt: str,
        tools: List[Dict[str, Any]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response with tool calling using LM Studio"""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.capabilities["max_tokens"]),
            )

            message = response.choices[0].message
            result = {"content": message.content, "tool_calls": []}

            # Extract tool calls if present
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    result["tool_calls"].append(
                        {
                            "id": tool_call.id,
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        }
                    )

            return result

        except Exception as e:
            raise Exception(f"LM Studio tool generation failed: {str(e)}")

    async def health_check(self) -> bool:
        """Check LM Studio health using comprehensive check"""
        try:
            health_result = await self.comprehensive_health_check()

            # Update availability based on comprehensive check
            self.is_available = (
                health_result["overall_health"]
                and health_result["summary"]["healthy_models"] > 0
            )

            return self.is_available

        except Exception as e:
            print(f"LM Studio health check failed: {str(e)}")
            self.is_available = False
            return False

    def get_capabilities(self) -> Dict[str, Any]:
        """Get LM Studio capabilities"""
        return self.capabilities

    async def get_available_models(self) -> List[str]:
        """Get available models from LM Studio"""
        try:
            models_response = await self.client.models.list()
            if models_response and models_response.data:
                return [model.id for model in models_response.data]
            else:
                return [self.model]  # Fallback to configured model
        except Exception:
            return [self.model]  # Fallback to configured model

    async def get_detailed_models(self) -> List[Dict[str, Any]]:
        """Get detailed model information from LM Studio REST API v0"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/api/v0/models") as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("data", [])
                    else:
                        return []
        except Exception as e:
            print(f"Failed to get detailed models from LM Studio: {str(e)}")
            return []

    async def test_individual_model(self, model_id: str) -> Dict[str, Any]:
        """Test a specific model's health and responsiveness"""
        try:
            start_time = time.time()

            # Test with a simple completion
            response = await self.client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5,
                temperature=0.1,
            )

            response_time = time.time() - start_time

            return {
                "model_id": model_id,
                "status": "healthy",
                "response_time": response_time,
                "test_response": response.choices[0].message.content[:50]
                if response.choices
                else "",
                "tokens_generated": response.usage.completion_tokens
                if response.usage
                else 0,
                "error": None,
            }

        except Exception as e:
            return {
                "model_id": model_id,
                "status": "unhealthy",
                "response_time": None,
                "test_response": None,
                "tokens_generated": 0,
                "error": str(e),
            }

    async def get_model_capabilities(self, model_id: str) -> List[str]:
        """Get capabilities for a specific model"""
        try:
            detailed_models = await self.get_detailed_models()
            for model in detailed_models:
                if model.get("id") == model_id:
                    return model.get("capabilities", [])
            return []
        except Exception:
            return []

    async def check_model_state(self, model_id: str) -> str:
        """Check if a specific model is loaded, not-loaded, or not available"""
        try:
            detailed_models = await self.get_detailed_models()
            for model in detailed_models:
                if model.get("id") == model_id:
                    return model.get("state", "not-available")
            return "not-available"
        except Exception:
            return "error"

    async def get_loaded_models(self) -> List[str]:
        """Get list of models currently loaded in memory"""
        try:
            detailed_models = await self.get_detailed_models()
            return [
                model.get("id")
                for model in detailed_models
                if model.get("state") == "loaded"
            ]
        except Exception:
            return []

    async def comprehensive_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check of LM Studio and all models"""
        health_result = {
            "server_status": "unknown",
            "overall_health": False,
            "models": {},
            "summary": {
                "total_models": 0,
                "loaded_models": 0,
                "healthy_models": 0,
                "unhealthy_models": 0,
            },
            "server_details": {
                "base_url": self.base_url,
                "openai_compatible": False,
                "rest_api_available": False,
            },
            "recommendations": [],
        }

        try:
            # Test basic server connectivity
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/v1/models", timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        health_result["server_details"]["openai_compatible"] = True
                        health_result["server_status"] = "accessible"

                async with session.get(
                    f"{self.base_url}/api/v0/models",
                    timeout=aiohttp.ClientTimeout(total=5),
                ) as response:
                    if response.status == 200:
                        health_result["server_details"]["rest_api_available"] = True

            # Get detailed model information
            detailed_models = await self.get_detailed_models()
            health_result["summary"]["total_models"] = len(detailed_models)
            health_result["summary"]["loaded_models"] = len(
                [m for m in detailed_models if m.get("state") == "loaded"]
            )

            # Test each loaded model individually
            loaded_models = await self.get_loaded_models()

            if loaded_models:
                # Test models in parallel for efficiency
                test_tasks = [
                    self.test_individual_model(model_id) for model_id in loaded_models
                ]
                model_tests = await asyncio.gather(*test_tasks, return_exceptions=True)

                for test_result in model_tests:
                    if isinstance(test_result, Exception):
                        continue

                    model_id = test_result.get("model_id", "unknown")
                    health_result["models"][model_id] = test_result

                    if test_result["status"] == "healthy":
                        health_result["summary"]["healthy_models"] += 1
                    else:
                        health_result["summary"]["unhealthy_models"] += 1
                        health_result["recommendations"].append(
                            f"Model {model_id} failed: {test_result.get('error', 'Unknown error')}"
                        )

            # Determine overall health
            if health_result["summary"]["healthy_models"] > 0:
                health_result["overall_health"] = True

            # Add recommendations based on state
            if health_result["summary"]["loaded_models"] == 0:
                health_result["recommendations"].append(
                    "No models are loaded. Load a model in LM Studio."
                )
            elif health_result["summary"]["healthy_models"] == 0:
                health_result["recommendations"].append(
                    "All loaded models are unhealthy. Check LM Studio logs."
                )
            elif (
                health_result["summary"]["healthy_models"]
                < health_result["summary"]["loaded_models"]
            ):
                health_result["recommendations"].append(
                    "Some models are unhealthy. Consider reloading them."
                )

        except Exception as e:
            health_result["server_status"] = "unreachable"
            health_result["overall_health"] = False
            health_result["recommendations"].append(
                f"Cannot connect to LM Studio: {str(e)}"
            )

        return health_result
