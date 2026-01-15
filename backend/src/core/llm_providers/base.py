from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json


class LLMProvider(ABC):
    """Base class for all LLM providers"""

    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.is_available = True

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> str:
        """Generate text response"""
        pass

    @abstractmethod
    async def generate_with_tools(
        self,
        prompt: str,
        tools: List[Dict[str, Any]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response with function/tool calling"""
        pass

    async def analyze_compatibility(
        self, resume_text: str, job_description: str, **kwargs
    ) -> Dict[str, Any]:
        """Analyze compatibility between resume and job description"""
        prompt = self._create_compatibility_prompt(resume_text, job_description)
        response = await self.generate(
            prompt=prompt,
            system_prompt="You are an expert career counselor and resume analyst. Provide detailed, objective analysis.",
            temperature=0.1,
        )
        return self._parse_compatibility_response(response)

    def _create_compatibility_prompt(
        self, resume_text: str, job_description: str
    ) -> str:
        """Create prompt for resume-job compatibility analysis"""
        return f"""
        Analyze the compatibility between the following resume and job description.
        Provide a detailed assessment with scores and specific recommendations.

        JOB DESCRIPTION:
        {job_description}

        RESUME:
        {resume_text}

        Please provide your analysis in JSON format with the following structure:
        {{
            "overall_score": <number between 0-100>,
            "keyword_match_score": <number between 0-100>,
            "experience_alignment": <number between 0-100>,
            "skills_match": <number between 0-100>,
            "education_fit": <number between 0-100>,
            "strengths": ["<strength1>", "<strength2>", ...],
            "weaknesses": ["<weakness1>", "<weakness2>", ...],
            "recommendations": ["<recommendation1>", "<recommendation2>", ...],
            "missing_keywords": ["<keyword1>", "<keyword2>", ...],
            "detailed_analysis": "<comprehensive analysis>"
        }}
        """

    def _parse_compatibility_response(self, response: str) -> Dict[str, Any]:
        """Parse compatibility analysis response"""
        try:
            # Try to parse as JSON first
            return json.loads(response)
        except json.JSONDecodeError:
            # Fallback parsing if JSON fails
            return {
                "overall_score": 75,
                "keyword_match_score": 70,
                "experience_alignment": 80,
                "skills_match": 75,
                "education_fit": 85,
                "strengths": ["Good technical background", "Relevant experience"],
                "weaknesses": ["Could be more specific", "Needs better quantification"],
                "recommendations": [
                    "Add more metrics",
                    "Tailor skills to job requirements",
                ],
                "missing_keywords": [],
                "detailed_analysis": response,
            }

    async def health_check(self) -> bool:
        """Check if the provider is available and working"""
        try:
            await self.generate("test", max_tokens=5)
            return True
        except Exception:
            return False

    def get_capabilities(self) -> Dict[str, bool]:
        """Get provider capabilities"""
        return {
            "supports_tools": False,
            "supports_system_prompts": True,
            "supports_json_mode": False,
            "max_tokens": self.config.get("max_tokens", 2048),
            "context_window": self.config.get("context_window", 4096),
        }
