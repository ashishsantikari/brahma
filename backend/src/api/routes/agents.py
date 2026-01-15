from fastapi import APIRouter, HTTPException
from typing import List
import uuid
import asyncio

from src.models.execution import Execution, ExecutionCreate, ExecutionStatus
from src.agents.resume_builder.agent import ResumeBuilderAgent
from src.database import db

router = APIRouter()


@router.post("/resume-builder", response_model=Execution)
async def create_resume(request: ExecutionCreate):
    """Create a tailored resume using the resume builder agent"""
    try:
        # Create execution record
        execution = Execution(
            id=str(uuid.uuid4()),
            agent_type="resume_builder",
            status=ExecutionStatus.PENDING,
            input_data=request.input_data,
            created_at=request.created_at,
        )

        # Store in database
        execution_id = await db.create_execution(execution.__dict__)

        # Start agent execution asynchronously
        agent = ResumeBuilderAgent()
        asyncio.create_task(agent.execute_async(execution_id, request.input_data))

        return execution

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/resume-builder/{execution_id}", response_model=Execution)
async def get_resume_execution(execution_id: str):
    """Get the status and result of a resume builder execution"""
    try:
        execution = await db.get_execution(execution_id)
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")
        return execution
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/resume-builder/{execution_id}/download")
async def download_resume_pdf(execution_id: str):
    """Download the generated resume PDF"""
    try:
        execution = await db.get_execution(execution_id)
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")

        # TODO: Implement actual PDF download from file system
        # For now, return a placeholder response
        return {
            "message": "PDF download not yet implemented",
            "execution_id": execution_id,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/resume-builder/{execution_id}/download")
async def download_resume(execution_id: str):
    """Download the generated resume PDF"""
    # TODO: Implement PDF download
    pass
