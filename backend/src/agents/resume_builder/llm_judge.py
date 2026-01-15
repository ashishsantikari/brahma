from typing import Dict, Any
import asyncio
import json
from pathlib import Path
import tempfile
import subprocess

from src.core.llm_providers import llm_manager


class LLMJudge:
    """LLM-based resume quality evaluator"""

    def __init__(self):
        # Use the LLM manager instead of direct OpenAI client
        pass

    async def evaluate_resume(
        self, pdf_bytes: bytes, job_description: str
    ) -> Dict[str, Any]:
        """Evaluate resume quality against job description"""
        try:
            # Extract text from PDF (simplified - in production use proper OCR)
            resume_text = await self._extract_pdf_text(pdf_bytes)

            # Evaluate using LLM
            evaluation = await self._evaluate_with_llm(resume_text, job_description)

            return evaluation

        except Exception as e:
            raise Exception(f"Resume evaluation failed: {str(e)}")

    async def _extract_pdf_text(self, pdf_bytes: bytes) -> str:
        """Extract text from PDF bytes"""
        # For now, return placeholder text
        # In production, use proper PDF text extraction library
        return """
        Software Engineer Resume
        
        John Doe
        john.doe@example.com
        
        EXPERIENCE
        Senior Software Engineer - Tech Company (2021-Present)
        - Developed scalable backend APIs using FastAPI
        - Built responsive frontend applications with React
        - Improved system performance by 40%
        
        EDUCATION
        Bachelor of Science in Computer Science
        University of Technology (2017-2021)
        
        SKILLS
        Python, JavaScript, React, FastAPI, PostgreSQL, Docker
        """

    async def _evaluate_with_llm(
        self, resume_text: str, job_description: str
    ) -> Dict[str, Any]:
        """Evaluate resume using LLM"""
        prompt = f"""
        You are an expert resume evaluator. Please evaluate the following resume against the job description and provide:
        
        1. A fit score from 0-100 (100 being perfect match)
        2. Detailed feedback on strengths and weaknesses
        3. Specific recommendations for improvement
        
        JOB DESCRIPTION:
        {job_description}
        
        RESUME:
        {resume_text}
        
        Please respond in JSON format with the following structure:
        {{
            "score": <number between 0-100>,
            "feedback": "<detailed feedback>",
            "strengths": ["<strength1>", "<strength2>", ...],
            "weaknesses": ["<weakness1>", "<weakness2>", ...],
            "recommendations": ["<recommendation1>", "<recommendation2>", ...],
            "ats_score": <number between 0-100>,
            "keyword_match": <percentage between 0-100>
        }}
        """

        # Use Perplexity for reasoning-based evaluation
        result = await llm_manager.analyze_with_fallback(
            resume_text=resume_text,
            job_description=job_description,
            preferred_provider="perplexity",
        )

        return result["analysis"]

    async def should_regenerate(self, evaluation: Dict[str, Any]) -> bool:
        """Determine if resume should be regenerated based on evaluation"""
        score = evaluation.get("score", 0)
        ats_score = evaluation.get("ats_score", 0)

        # Regenerate if scores are below thresholds
        return score < 70 or ats_score < 80

    async def get_regeneration_feedback(self, evaluation: Dict[str, Any]) -> str:
        """Get specific feedback for resume regeneration"""
        recommendations = evaluation.get("recommendations", [])
        weaknesses = evaluation.get("weaknesses", [])

        feedback = "Please improve the resume by addressing these issues:\n"

        if weaknesses:
            feedback += "Weaknesses to fix:\n"
            for weakness in weaknesses:
                feedback += f"- {weakness}\n"

        if recommendations:
            feedback += "Specific recommendations:\n"
            for rec in recommendations:
                feedback += f"- {rec}\n"

        return feedback
