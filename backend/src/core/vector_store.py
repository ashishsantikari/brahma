import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from src.core.config import settings


class VectorStore:
    def __init__(self):
        try:
            self.client = chromadb.HttpClient(
                host=settings.chromadb_host, port=settings.chromadb_port
            )
            self._ensure_collections()
            self.available = True
        except Exception as e:
            print(f"Warning: ChromaDB not available: {e}")
            self.available = False

    def _ensure_collections(self):
        """Ensure required collections exist"""
        # Collection for candidate experiences
        try:
            self.experiences_collection = self.client.get_collection(
                "candidate_experiences"
            )
        except chromadb.exceptions.CollectionNotFoundError:
            self.experiences_collection = self.client.create_collection(
                "candidate_experiences"
            )

        # Collection for candidate skills
        try:
            self.skills_collection = self.client.get_collection("candidate_skills")
        except chromadb.exceptions.CollectionNotFoundError:
            self.skills_collection = self.client.create_collection("candidate_skills")

        # Collection for candidate projects
        try:
            self.projects_collection = self.client.get_collection("candidate_projects")
        except chromadb.exceptions.CollectionNotFoundError:
            self.projects_collection = self.client.create_collection(
                "candidate_projects"
            )

    async def ingest_candidate_data(
        self, candidate_id: str, content: bytes, filename: str
    ):
        """Ingest candidate CV/resume data into vector store"""
        if not self.available:
            print("Warning: Vector store not available, skipping data ingestion")
            return "mock_doc_id"

        # TODO: Implement document parsing and chunking
        # For now, create a simple placeholder
        document_id = str(uuid.uuid4())

        # Add to experiences collection
        self.experiences_collection.add(
            documents=[f"Candidate {candidate_id} experience from {filename}"],
            metadatas=[
                {
                    "candidate_id": candidate_id,
                    "filename": filename,
                    "type": "experience",
                    "created_at": datetime.utcnow().isoformat(),
                }
            ],
            ids=[document_id],
        )

        return document_id

    async def search_candidate_data(
        self, candidate_id: str, query: str, limit: int = 5
    ):
        """Search candidate data using vector similarity"""
        if not self.available:
            print("Warning: Vector store not available, returning empty results")
            return {"experiences": [], "skills": [], "projects": []}

        # Search experiences
        experience_results = self.experiences_collection.query(
            query_texts=[query], where={"candidate_id": candidate_id}, n_results=limit
        )

        # Search skills
        skills_results = self.skills_collection.query(
            query_texts=[query], where={"candidate_id": candidate_id}, n_results=limit
        )

        # Search projects
        projects_results = self.projects_collection.query(
            query_texts=[query], where={"candidate_id": candidate_id}, n_results=limit
        )

        return {
            "experiences": experience_results,
            "skills": skills_results,
            "projects": projects_results,
        }

    async def add_experience(self, candidate_id: str, experience_data: Dict[str, Any]):
        """Add work experience to vector store"""
        document_id = str(uuid.uuid4())

        # Create searchable text from experience
        searchable_text = f"""
        {experience_data.get("position", "")} at {experience_data.get("company", "")}
        {experience_data.get("description", "")}
        Achievements: {" ".join(experience_data.get("achievements", []))}
        Skills: {" ".join(experience_data.get("skills_used", []))}
        """

        self.experiences_collection.add(
            documents=[searchable_text.strip()],
            metadatas=[
                {
                    "candidate_id": candidate_id,
                    "type": "experience",
                    "company": experience_data.get("company", ""),
                    "position": experience_data.get("position", ""),
                    "created_at": datetime.utcnow().isoformat(),
                    **experience_data,
                }
            ],
            ids=[document_id],
        )

        return document_id

    async def add_skills(self, candidate_id: str, skills: List[str]):
        """Add skills to vector store"""
        for skill in skills:
            document_id = str(uuid.uuid4())

            self.skills_collection.add(
                documents=[skill],
                metadatas=[
                    {
                        "candidate_id": candidate_id,
                        "type": "skill",
                        "skill_name": skill,
                        "created_at": datetime.utcnow().isoformat(),
                    }
                ],
                ids=[document_id],
            )

    async def add_project(self, candidate_id: str, project_data: Dict[str, Any]):
        """Add project to vector store"""
        document_id = str(uuid.uuid4())

        # Create searchable text from project
        searchable_text = f"""
        {project_data.get("name", "")}
        {project_data.get("description", "")}
        Technologies: {" ".join(project_data.get("technologies", []))}
        Achievements: {" ".join(project_data.get("achievements", []))}
        """

        self.projects_collection.add(
            documents=[searchable_text.strip()],
            metadatas=[
                {
                    "candidate_id": candidate_id,
                    "type": "project",
                    "project_name": project_data.get("name", ""),
                    "created_at": datetime.utcnow().isoformat(),
                    **project_data,
                }
            ],
            ids=[document_id],
        )

        return document_id
