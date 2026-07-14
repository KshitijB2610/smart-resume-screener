from typing import List, Optional
from pydantic import BaseModel, Field


class ExtractedProfile(BaseModel):
    name: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience_years: Optional[float] = None
    education: List[str] = Field(default_factory=list)
    summary: Optional[str] = None


class ResumeOut(BaseModel):
    resume_id: str
    filename: str
    profile: ExtractedProfile
    raw_text_preview: str


class JobDescriptionIn(BaseModel):
    title: str
    description: str


class JobDescriptionOut(BaseModel):
    job_id: str
    title: str
    description: str


class MatchRequest(BaseModel):
    job_id: str
    resume_ids: Optional[List[str]] = None


class MatchResult(BaseModel):
    resume_id: str
    filename: str
    candidate_name: Optional[str]
    score: float
    justification: str


class ShortlistResponse(BaseModel):
    job_id: str
    threshold: float
    results: List[MatchResult]
