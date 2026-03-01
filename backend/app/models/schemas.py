from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class JobBase(BaseModel):
    company_name: str
    job_title: str
    location: Optional[str] = None
    short_description: Optional[str] = None
    full_description: Optional[str] = None
    source: Optional[str] = None
    apply_url: Optional[str] = None
    salary_range: Optional[str] = None
    job_type: Optional[str] = None


class JobCreate(JobBase):
    pass


class JobResponse(JobBase):
    id: str
    scraped_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NLPAnalysis(BaseModel):
    must_have_skills: List[str] = []
    good_to_have_skills: List[str] = []
    tools: List[str] = []
    experience_required: str = ""
    top_keywords: List[str] = []
    resume_suggestions: List[str] = []


class JobDetailResponse(JobResponse):
    nlp_analysis: Optional[NLPAnalysis] = None


class ResumeAnalysisResponse(BaseModel):
    match_score: int
    missing_skills: List[str] = []
    suggested_keywords: List[str] = []
    improvement_tips: List[str] = []
    matched_skills: List[str] = []


class ResumeTailorResponse(BaseModel):
    tailored_text: str


class SearchParams(BaseModel):
    role: str
    location: Optional[str] = "Remote"
    page: int = 1
    limit: int = 20
