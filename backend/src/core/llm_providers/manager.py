from typing import Dict, Any, Optional, List
import asyncio
import logging

from .base import LLMProvider
from .lmstudio import LMStudioProvider
from .perplexity import PerplexityProvider
from ..config import settings

logger = logging.getLogger(__name__)


class LLMProviderManager:
    """Manages multiple LLM providers with fallback and routing capabilities"""

    def __init__(self):
        self.providers: Dict[str, LLMProvider] = {}
        self.default_providers: Dict[str, str] = {}
        self._load_providers()
        self._set_defaults()

    def _load_providers(self):
        """Load all configured LLM providers"""
        try:
            # Load LM Studio provider
            if hasattr(settings, "lmstudio_base_url"):
                self.providers["lmstudio"] = LMStudioProvider(
                    base_url=settings.lmstudio_base_url,
                    api_key=getattr(settings, "lmstudio_api_key", None),
                    model=getattr(settings, "lmstudio_model", "local-model"),
                )
                logger.info("LM Studio provider loaded")

            # Load Perplexity provider
            if hasattr(settings, "perplexity_api_key") and settings.perplexity_api_key:
                self.providers["perplexity"] = PerplexityProvider(
                    api_key=settings.perplexity_api_key,
                    model=getattr(settings, "perplexity_model", "sonar-pro"),
                )
                logger.info("Perplexity provider loaded")

        except Exception as e:
            logger.error(f"Failed to load LLM providers: {str(e)}")

    def _set_defaults(self):
        """Set default providers for different task types"""
        self.default_providers = {
            "content_generation": getattr(
                settings, "default_content_generator", "lmstudio"
            ),
            "reasoning": getattr(settings, "default_reasoning_provider", "perplexity"),
            "tool_calling": getattr(settings, "default_tool_provider", "lmstudio"),
            "analysis": getattr(settings, "default_analysis_provider", "perplexity"),
        }

    def get_provider(self, provider_name: str) -> Optional[LLMProvider]:
        """Get a specific provider by name"""
        return self.providers.get(provider_name)

    def get_provider_for_task(
        self, task_type: str, fallback: bool = True
    ) -> Optional[LLMProvider]:
        """Get the best provider for a specific task type"""
        default_provider_name = self.default_providers.get(task_type)

        # Try the default provider first
        if default_provider_name:
            provider = self.providers.get(default_provider_name)
            if provider and provider.is_available:
                return provider
            elif provider and fallback:
                # Try health check
                asyncio.create_task(provider.health_check())

        # Try fallback providers
        if fallback:
            for name, provider in self.providers.items():
                if provider.is_available and name != default_provider_name:
                    # Check if provider supports the task type
                    capabilities = provider.get_capabilities()
                    if self._can_handle_task(task_type, capabilities, name):
                        logger.info(f"Falling back to {name} for task {task_type}")
                        return provider

        return None

    def _can_handle_task(
        self, task_type: str, capabilities: Dict[str, Any], provider_name: str
    ) -> bool:
        """Check if a provider can handle a specific task type"""
        if task_type == "tool_calling" and not capabilities.get(
            "supports_tools", False
        ):
            return False

        # For reasoning tasks, prefer Perplexity but allow others
        if task_type == "reasoning" and provider_name == "perplexity":
            return True

        return True

    async def health_check_all(self) -> Dict[str, Any]:
        """Check health of all providers with detailed information"""
        results = {}
        tasks = []

        for name, provider in self.providers.items():
            task = asyncio.create_task(self._detailed_health_check(name, provider))
            tasks.append((name, task))

        for name, task in tasks:
            try:
                results[name] = await task
                status = (
                    "healthy"
                    if results[name].get("is_available", False)
                    else "unhealthy"
                )
                logger.info(f"Provider {name} health check: {status}")
            except Exception as e:
                results[name] = {
                    "is_available": False,
                    "error": str(e),
                    "status": "error",
                }
                logger.error(f"Provider {name} health check failed: {str(e)}")

        return results

    async def _detailed_health_check(
        self, name: str, provider: LLMProvider
    ) -> Dict[str, Any]:
        """Perform detailed health check for a specific provider"""
        try:
            # Basic health check
            basic_health = await provider.health_check()

            result = {
                "is_available": basic_health,
                "capabilities": provider.get_capabilities(),
                "provider_type": provider.name,
            }

            # For LM Studio, get detailed health information
            if name == "lmstudio" and hasattr(provider, "comprehensive_health_check"):
                detailed_health = await provider.comprehensive_health_check()
                result.update(
                    {
                        "detailed": detailed_health,
                        "models": detailed_health.get("models", {}),
                        "summary": detailed_health.get("summary", {}),
                        "recommendations": detailed_health.get("recommendations", []),
                    }
                )

            return result

        except Exception as e:
            return {
                "is_available": False,
                "error": str(e),
                "provider_type": provider.name,
                "status": "error",
            }

    def get_available_providers(self) -> List[str]:
        """Get list of available provider names"""
        return [
            name for name, provider in self.providers.items() if provider.is_available
        ]

    def get_provider_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all providers"""
        info = {}
        for name, provider in self.providers.items():
            info[name] = {
                "name": provider.name,
                "is_available": provider.is_available,
                "capabilities": provider.get_capabilities(),
            }
        return info

    async def generate_with_fallback(
        self,
        prompt: str,
        task_type: str = "content_generation",
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        preferred_provider: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate text with automatic fallback support"""

        # Try preferred provider first
        if preferred_provider:
            provider = self.get_provider(preferred_provider)
            if provider and provider.is_available:
                try:
                    response = await provider.generate(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        **kwargs,
                    )
                    return {
                        "content": response,
                        "provider": preferred_provider,
                        "fallback_used": False,
                    }
                except Exception as e:
                    logger.warning(
                        f"Preferred provider {preferred_provider} failed: {str(e)}"
                    )

        # Try task-appropriate provider
        provider = self.get_provider_for_task(task_type, fallback=True)
        if provider:
            try:
                response = await provider.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs,
                )
                return {
                    "content": response,
                    "provider": provider.name,
                    "fallback_used": False,
                }
            except Exception as e:
                logger.error(f"Provider {provider.name} failed: {str(e)}")

        # Try any available provider
        for name, provider in self.providers.items():
            if provider.is_available:
                try:
                    response = await provider.generate(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        **kwargs,
                    )
                    return {
                        "content": response,
                        "provider": name,
                        "fallback_used": True,
                    }
                except Exception as e:
                    logger.error(f"Provider {name} failed: {str(e)}")

        raise Exception(
            "All LLM providers are unavailable or failed to generate response"
        )

    async def analyze_with_fallback(
        self,
        resume_text: str,
        job_description: str,
        preferred_provider: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Analyze compatibility with fallback support"""

        # Try preferred provider first
        if preferred_provider:
            provider = self.get_provider(preferred_provider)
            if provider and provider.is_available:
                try:
                    analysis = await provider.analyze_compatibility(
                        resume_text, job_description
                    )
                    return {
                        "analysis": analysis,
                        "provider": preferred_provider,
                        "fallback_used": False,
                    }
                except Exception as e:
                    logger.warning(
                        f"Preferred provider {preferred_provider} failed: {str(e)}"
                    )

        # Try Perplexity for analysis (preferred for reasoning tasks)
        provider = self.get_provider("perplexity")
        if provider and provider.is_available:
            try:
                analysis = await provider.analyze_compatibility(
                    resume_text, job_description
                )
                return {
                    "analysis": analysis,
                    "provider": "perplexity",
                    "fallback_used": False,
                }
            except Exception as e:
                logger.error(f"Perplexity analysis failed: {str(e)}")

        # Try any available provider
        for name, provider in self.providers.items():
            if provider.is_available:
                try:
                    analysis = await provider.analyze_compatibility(
                        resume_text, job_description
                    )
                    return {
                        "analysis": analysis,
                        "provider": name,
                        "fallback_used": True,
                    }
                except Exception as e:
                    logger.error(f"Provider {name} analysis failed: {str(e)}")

        raise Exception("All LLM providers are unavailable or failed to analyze")


# Global instance
llm_manager = LLMProviderManager()
