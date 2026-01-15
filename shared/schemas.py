from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Execution(BaseModel):
    id: str
    agent_type: str
    status: ExecutionStatus
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    progress: Optional[float] = 0.0
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class ExecutionCreate(BaseModel):
    agent_type: str
    input_data: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Candidate(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = []
    experience_count: int = 0
    education_count: int = 0
    project_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class ResumeJudgeResult(BaseModel):
    score: float = Field(ge=0, le=100)
    feedback: str
    strengths: List[str] = []
    weaknesses: List[str] = []
    recommendations: List[str] = []
    ats_score: float = Field(ge=0, le=100)
    keyword_match: float = Field(ge=0, le=100)
