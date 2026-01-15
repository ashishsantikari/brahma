from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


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


class CandidateCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = []


class CandidateUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    skills: Optional[List[str]] = None


class Experience(BaseModel):
    id: str
    candidate_id: str
    company: str
    position: str
    location: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    current: bool = False
    description: Optional[str] = None
    achievements: List[str] = []
    skills_used: List[str] = []
    created_at: datetime


class Education(BaseModel):
    id: str
    candidate_id: str
    institution: str
    degree: str
    field: Optional[str] = None
    location: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    current: bool = False
    gpa: Optional[float] = None
    achievements: List[str] = []
    created_at: datetime


class Project(BaseModel):
    id: str
    candidate_id: str
    name: str
    description: str
    technologies: List[str] = []
    start_date: datetime
    end_date: Optional[datetime] = None
    current: bool = False
    url: Optional[str] = None
    github_url: Optional[str] = None
    achievements: List[str] = []
    created_at: datetime
