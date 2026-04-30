from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    name: str
    title: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    summary: Optional[str] = None
    location: Optional[str] = None


class ExperienceItem(BaseModel):
    company: Optional[str] = None
    title: Optional[str] = None
    period: Optional[str] = None
    description: Optional[str] = None


class ProjectItem(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    duration: Optional[str] = None
    summary: Optional[str] = None


class EducationItem(BaseModel):
    school: Optional[str] = None
    degree: Optional[str] = None
    period: Optional[str] = None
    description: Optional[str] = None


class GenerateResumeRequest(BaseModel):
    job_title: str
    job_description: str
    candidate_profile: CandidateProfile
    experiences: List[ExperienceItem] = []
    projects: List[ProjectItem] = []
    skills: List[str] = []
    education: List[EducationItem] = []
    extra_notes: Optional[str] = None
    output_format: Optional[str] = "text"


class ResumeResponse(BaseModel):
    resume_text: str
    metadata: Dict[str, Any] = {}


class ApiKeyCreateRequest(BaseModel):
    owner: Optional[str] = None
    quota: Optional[int] = Field(None, ge=0)


class ApiKeyCreateResponse(BaseModel):
    key: str
    owner: Optional[str]
    quota: int
    enabled: bool
    expires_at: Optional[datetime]


class ApiKeyItem(BaseModel):
    id: int
    key: str
    owner: Optional[str]
    quota: int
    enabled: bool
    created_at: datetime
    expires_at: Optional[datetime]


class ApiKeyUpdateRequest(BaseModel):
    quota: Optional[int] = Field(None, ge=0)
    enabled: Optional[bool] = None


class ApiKeyStatus(BaseModel):
    owner: Optional[str]
    quota: int
    enabled: bool
    expires_at: Optional[datetime]


class ParseResumeResponse(BaseModel):
    candidate_profile: CandidateProfile
    skills: List[str] = []
    experiences: List[ExperienceItem] = []
    projects: List[ProjectItem] = []
    education: List[EducationItem] = []
