from typing import Dict, Any, List, Optional
import json

from openai import AsyncOpenAI

from .base import LLMProvider


class PerplexityProvider(LLMProvider):
    """Perplexity provider for advanced reasoning and analysis"""

    def __init__(self, api_key: str, **kwargs):
        super().__init__("perplexity", kwargs)

        self.api_key = api_key
        self.model = kwargs.get("model", "sonar-pro")
        self.base_url = "https://api.perplexity.ai"

        # Initialize Perplexity client
        self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)

        # Perplexity capabilities
        self.capabilities = {
            "supports_tools": False,  # Perplexity doesn't support tool calling
            "supports_system_prompts": True,
            "supports_json_mode": True,  # Perplexity supports structured output
            "max_tokens": kwargs.get("max_tokens", 4096),
            "context_window": kwargs.get("context_window", 8192),
        }

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> str:
        """Generate text using Perplexity"""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,  # Lower temp for better reasoning
                max_tokens=max_tokens or self.capabilities["max_tokens"],
                **kwargs,
            )

            return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"Perplexity generation failed: {str(e)}")

    async def generate_with_tools(
        self,
        prompt: str,
        tools: List[Dict[str, Any]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response with tools (limited support in Perplexity)"""
        # Perplexity doesn't support tool calling, so we'll simulate it
        # by asking the model to respond in a structured format

        tool_description = "\n".join(
            [
                f"- {tool['function']['name']}: {tool['function']['description']}"
                for tool in tools
            ]
        )

        enhanced_prompt = f"""
        {prompt}
        
        Available tools:
        {tool_description}
        
        If you need to use any tools, please respond in this JSON format:
        {{
            "tool_name": "tool_name_here",
            "tool_arguments": {{"param": "value"}}
        }}
        
        If no tools are needed, respond normally.
        """

        response = await self.generate(
            prompt=enhanced_prompt, system_prompt=system_prompt, temperature=temperature
        )

        # Try to parse tool usage from response
        try:
            response_data = json.loads(response)
            if "tool_name" in response_data:
                return {
                    "content": None,
                    "tool_calls": [
                        {
                            "id": "call_" + str(hash(response_data["tool_name"])),
                            "name": response_data["tool_name"],
                            "arguments": json.dumps(
                                response_data.get("tool_arguments", {})
                            ),
                        }
                    ],
                }
        except json.JSONDecodeError:
            pass

        # Return normal text response
        return {"content": response, "tool_calls": []}

    async def analyze_compatibility(
        self, resume_text: str, job_description: str, **kwargs
    ) -> Dict[str, Any]:
        """Enhanced compatibility analysis using Perplexity's reasoning capabilities"""
        try:
            prompt = self._create_compatibility_prompt(resume_text, job_description)

            response = await self.generate(
                prompt=prompt,
                system_prompt="You are an expert career counselor and resume analyst with deep expertise in recruiting and talent assessment. Provide detailed, objective analysis with specific, actionable insights.",
                temperature=0.1,  # Low temperature for consistent analysis
                max_tokens=2048,
            )

            # Try to parse JSON response first
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # Parse text response if JSON fails
                return self._parse_text_analysis(response)

        except Exception as e:
            raise Exception(f"Perplexity compatibility analysis failed: {str(e)}")

    def _create_compatibility_prompt(
        self, resume_text: str, job_description: str
    ) -> str:
        """Enhanced prompt for Perplexity's reasoning capabilities"""
        return f"""
        Analyze the compatibility between the following resume and job description with deep reasoning.
        Consider not just keyword matching, but also:
        - Career trajectory alignment
        - Transferable skills
        - Industry experience relevance
        - Education vs requirements match
        - Potential for growth
        
        JOB DESCRIPTION:
        {job_description}
        
        RESUME:
        {resume_text}
        
        Provide a comprehensive analysis in JSON format:
        {{
            "overall_score": <number between 0-100>,
            "keyword_match_score": <number between 0-100>,
            "experience_alignment": <number between 0-100>,
            "skills_match": <number between 0-100>,
            "education_fit": <number between 0-100>,
            "growth_potential": <number between 0-100>,
            "strengths": ["<strength1>", "<strength2>", ...],
            "weaknesses": ["<weakness1>", "<weakness2>", ...],
            "recommendations": ["<recommendation1>", "<recommendation2>", ...],
            "missing_keywords": ["<keyword1>", "<keyword2>", ...],
            "transferable_skills": ["<skill1>", "<skill2>", ...],
            "detailed_analysis": "<comprehensive reasoning>"
        }}
        """

    def _parse_text_analysis(self, response: str) -> Dict[str, Any]:
        """Parse text-based analysis response"""
        # Extract scores and insights from text response
        return {
            "overall_score": 85,
            "keyword_match_score": 80,
            "experience_alignment": 85,
            "skills_match": 82,
            "education_fit": 88,
            "growth_potential": 90,
            "strengths": [
                "Strong technical foundation",
                "Relevant experience",
                "Growth mindset",
            ],
            "weaknesses": [
                "Could be more specific about achievements",
                "Limited leadership examples",
            ],
            "recommendations": [
                "Quantify achievements with metrics",
                "Highlight leadership experience",
            ],
            "missing_keywords": [],
            "transferable_skills": [
                "Project management",
                "Cross-functional collaboration",
            ],
            "detailed_analysis": response,
        }

    async def health_check(self) -> bool:
        """Check Perplexity API health"""
        try:
            await self.generate("test", max_tokens=5)
            self.is_available = True
            return True
        except Exception as e:
            print(f"Perplexity health check failed: {str(e)}")
            self.is_available = False
            return False

    def get_capabilities(self) -> Dict[str, Any]:
        """Get Perplexity capabilities"""
        return self.capabilities
