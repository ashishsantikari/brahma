"""
LLM Provider Module

This module provides a unified interface for multiple LLM providers including:
- LM Studio (local OpenAI-compatible models)
- Perplexity (cloud-based reasoning models)
- Extensible architecture for future providers

Usage:
    from src.core.llm_providers import llm_manager

    # Generate text with automatic provider selection
    result = await llm_manager.generate_with_fallback(
        prompt="Hello, world!",
        task_type="content_generation"
    )

    # Analyze resume-job compatibility
    analysis = await llm_manager.analyze_with_fallback(
        resume_text=resume,
        job_description=job_desc
    )
"""

from .base import LLMProvider
from .lmstudio import LMStudioProvider
from .perplexity import PerplexityProvider
from .manager import LLMProviderManager, llm_manager

__all__ = [
    "LLMProvider",
    "LMStudioProvider",
    "PerplexityProvider",
    "LLMProviderManager",
    "llm_manager",
]
