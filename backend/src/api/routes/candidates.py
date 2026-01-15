from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List, Optional
import uuid

from src.models.candidate import Candidate, CandidateCreate
from src.core.vector_store import VectorStore
from src.database import db

router = APIRouter()


@router.post("/", response_model=Candidate)
async def create_candidate(candidate: CandidateCreate):
    """Create a new candidate profile"""
    try:
        # Generate unique ID
        candidate_id = str(uuid.uuid4())
        candidate_data = {**candidate.__dict__, "id": candidate_id}

        # Store in database
        created_id = await db.create_candidate(candidate_data)
        return {**candidate_data, "id": created_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[Candidate])
async def get_candidates():
    """Get all candidates"""
    try:
        candidates = await db.get_candidates()
        return candidates
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{candidate_id}", response_model=Candidate)
async def get_candidate(candidate_id: str):
    """Get a specific candidate by ID"""
    try:
        candidate = await db.get_candidate(candidate_id)
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        return candidate
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[Candidate])
async def get_candidates():
    """Get all candidates"""
    # TODO: Implement database lookup
    return []


@router.get("/{candidate_id}", response_model=Candidate)
async def get_candidate(candidate_id: str):
    """Get a specific candidate by ID"""
    # TODO: Implement database lookup
    pass


@router.post("/{candidate_id}/experience")
async def add_experience(candidate_id: str, file: UploadFile = File(...)):
    """Upload and process candidate experience (CV, resume, etc.)"""
    try:
        # Read file content
        content = await file.read()

        # Process and store in vector database
        vector_store = VectorStore()
        await vector_store.ingest_candidate_data(candidate_id, content, file.filename)

        return {"status": "success", "message": "Experience data ingested successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{candidate_id}/search")
async def search_candidate_experience(candidate_id: str, query: str):
    """Search candidate experience using vector similarity"""
    try:
        vector_store = VectorStore()
        results = await vector_store.search_candidate_data(candidate_id, query)
        return {"results": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
