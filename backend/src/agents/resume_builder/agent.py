from typing import Dict, Any, List
import asyncio
import json
from pathlib import Path
import tempfile
import subprocess

from src.agents.base_agent import BaseAgent
from src.core.vector_store import VectorStore
from src.core.llm_providers import llm_manager
from src.utils.latex_processor import LaTeXProcessor
from src.agents.resume_builder.llm_judge import LLMJudge


class ResumeBuilderAgent(BaseAgent):
    """Agent for creating tailored resumes using RAG and LaTeX templates"""

    def __init__(self):
        super().__init__()
        self.latex_processor = LaTeXProcessor(
            template_path=Path(__file__).parent / "templates" / "resume.tex"
        )
        self.llm_judge = LLMJudge()

    async def execute(
        self, execution_id: str, input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute resume building process"""
        try:
            # Extract input parameters
            candidate_id = input_data.get("candidate_id", "default")
            job_description = input_data.get("job_description", "")
            job_url = input_data.get("job_url", "")

            # Step 1: Analyze job description
            await self._update_execution_progress(execution_id, 10.0)
            job_analysis = await self._analyze_job_description(job_description, job_url)

            # Step 2: Retrieve relevant candidate experience using RAG
            await self._update_execution_progress(execution_id, 30.0)
            relevant_experience = await self._retrieve_relevant_experience(
                candidate_id, job_analysis
            )

            # Step 3: Generate resume content using LLM
            await self._update_execution_progress(execution_id, 50.0)
            resume_content = await self._generate_resume_content(
                job_analysis, relevant_experience
            )

            # Step 4: Render LaTeX template
            await self._update_execution_progress(execution_id, 70.0)
            pdf_bytes = await self._render_latex_resume(resume_content)

            # Step 5: Judge resume quality
            await self._update_execution_progress(execution_id, 85.0)
            judge_result = await self._judge_resume_quality(pdf_bytes, job_description)

            # Step 6: Return results
            await self._update_execution_progress(execution_id, 100.0)

            return {
                "pdf_bytes": pdf_bytes,
                "judge_score": judge_result["score"],
                "judge_feedback": judge_result["feedback"],
                "job_analysis": job_analysis,
                "resume_content": resume_content,
            }

        except Exception as e:
            raise Exception(f"Resume building failed: {str(e)}")

    async def _analyze_job_description(
        self, job_description: str, job_url: str
    ) -> Dict[str, Any]:
        """Analyze job description to extract requirements and keywords"""
        try:
            # Use Perplexity for complex job analysis
            prompt = f"""
            Analyze the following job description and extract key information.
            Focus on technical requirements, skills, experience level, and role details.
            
            Job Description:
            {job_description}
            
            Job URL: {job_url}
            
            Provide analysis in JSON format:
            {{
                "title": "Job title",
                "required_skills": ["skill1", "skill2", ...],
                "experience_level": "Entry/Mid/Senior/Lead",
                "keywords": ["keyword1", "keyword2", ...],
                "responsibilities": ["responsibility1", "responsibility2", ...],
                "qualifications": ["qualification1", "qualification2", ...],
                "summary": "Brief summary of the role"
            }}
            """

            result = await llm_manager.generate_with_fallback(
                prompt=prompt,
                task_type="reasoning",
                system_prompt="You are an expert job analyst and career counselor. Extract and analyze job requirements accurately.",
                temperature=0.1,
            )

            # Parse the JSON response
            import json

            try:
                return json.loads(result["content"])
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return self._fallback_job_analysis()

        except Exception as e:
            print(f"Job analysis failed: {str(e)}")
            return self._fallback_job_analysis()

    def _fallback_job_analysis(self) -> Dict[str, Any]:
        """Fallback job analysis when LLM fails"""
        return {
            "title": "Software Engineer",
            "required_skills": ["Python", "JavaScript", "React", "FastAPI"],
            "experience_level": "Mid-level",
            "keywords": ["backend", "frontend", "full-stack", "API"],
            "responsibilities": [
                "Develop software applications",
                "Maintain code quality",
            ],
            "qualifications": [
                "Bachelor's degree in Computer Science",
                "3+ years experience",
            ],
            "summary": "Looking for a full-stack developer with Python and React experience",
        }

    async def _retrieve_relevant_experience(
        self, candidate_id: str, job_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Retrieve relevant candidate experience using vector search"""
        # Create search query from job analysis
        search_query = f"""
        {job_analysis.get("title", "")} 
        {" ".join(job_analysis.get("required_skills", []))}
        {" ".join(job_analysis.get("keywords", []))}
        """

        # Search vector store
        search_results = await self.vector_store.search_candidate_data(
            candidate_id=candidate_id, query=search_query, limit=10
        )

        return {
            "experiences": search_results.get("experiences", {}),
            "skills": search_results.get("skills", {}),
            "projects": search_results.get("projects", {}),
        }

    async def _generate_resume_content(
        self, job_analysis: Dict[str, Any], relevant_experience: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate resume content using LLM"""
        try:
            # Create comprehensive prompt for resume generation
            prompt = f"""
            Generate a tailored resume based on the job analysis and candidate experience.
            
            JOB ANALYSIS:
            {json.dumps(job_analysis, indent=2)}
            
            RELEVANT CANDIDATE EXPERIENCE:
            {json.dumps(relevant_experience, indent=2)}
            
            Generate a complete resume in JSON format with the following structure:
            {{
                "contact": {{
                    "name": "Candidate Name",
                    "email": "email@example.com",
                    "phone": "+1-555-0123",
                    "location": "City, State",
                    "linkedin": "https://linkedin.com/in/...",
                    "github": "https://github.com/..."
                }},
                "summary": "Professional summary tailored to the job",
                "skills": ["skill1", "skill2", ...],
                "experience": [
                    {{
                        "company": "Company Name",
                        "position": "Position Title",
                        "location": "City, State",
                        "dates": "YYYY - YYYY",
                        "achievements": ["achievement1", "achievement2", ...]
                    }}
                ],
                "education": [
                    {{
                        "institution": "University Name",
                        "degree": "Degree Name",
                        "location": "City, State",
                        "dates": "YYYY - YYYY"
                    }}
                ],
                "projects": [
                    {{
                        "name": "Project Name",
                        "technologies": ["tech1", "tech2", ...],
                        "description": "Brief project description",
                        "achievements": ["achievement1", "achievement2", ...]
                    }}
                ]
            }}
            
            Make the resume ATS-friendly, concise, and highly relevant to the job requirements.
            Focus on achievements with quantifiable results where possible.
            """
            
            result = await llm_manager.generate_with_fallback(
                prompt=prompt,
                task_type="content_generation",
                system_prompt="You are an expert resume writer and career coach. Create compelling, ATS-friendly resumes that highlight candidate strengths.",
                temperature=0.7
            )
            
            # Parse the JSON response
            import json
            try:
                return json.loads(result["content"])
            except json.JSONDecodeError:
                # Fallback to default resume structure
                return self._fallback_resume_content(job_analysis)
                
        except Exception as e:
            print(f"Resume content generation failed: {str(e)}")
            return self._fallback_resume_content(job_analysis)
    
    def _fallback_resume_content(self, job_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback resume content when LLM fails"""
        return {
            "contact": {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "+1-555-0123",
                "location": "San Francisco, CA",
                "linkedin": "https://linkedin.com/in/johndoe",
                "github": "https://github.com/johndoe",
            },
            "summary": f"Experienced {job_analysis.get('title', 'Software Engineer')} with expertise in {', '.join(job_analysis.get('required_skills', [])[:3])}",
            "skills": job_analysis.get("required_skills", []),
            "experience": [
                {
                    "company": "Tech Company",
                    "position": "Senior Software Engineer",
                    "location": "San Francisco, CA",
                    "dates": "2021 - Present",
                    "achievements": [
                        "Developed scalable backend APIs using FastAPI",
                        "Built responsive frontend applications with React",
                        "Improved system performance by 40%",
                    ],
                }
            ],
            "education": [
                {
                    "institution": "University of Technology",
                    "degree": "Bachelor of Science in Computer Science",
                    "location": "Stanford, CA",
                    "dates": "2017 - 2021",
                }
            ],
            "projects": [
                {
                    "name": "E-commerce Platform",
                    "technologies": ["React", "FastAPI", "PostgreSQL"],
                    "description": "Full-stack e-commerce solution",
                    "achievements": ["Handled 10k+ daily users", "99.9% uptime"],
                }
            ],
        }

    async def _render_latex_resume(self, resume_content: Dict[str, Any]) -> bytes:
        """Render LaTeX template with resume content"""
        return await self.latex_processor.render_resume(resume_content)

    async def _judge_resume_quality(
        self, pdf_bytes: bytes, job_description: str
    ) -> Dict[str, Any]:
        """Judge resume quality using LLM"""
        return await self.llm_judge.evaluate_resume(pdf_bytes, job_description)
