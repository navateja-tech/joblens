from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.database import get_db
from app.models.job import Job
from app.database.database import get_db
from app.models.job import Job
from app.models.schemas import ResumeAnalysisResponse
from app.services.resume_matcher import analyze_resume
from app.services.nlp_engine import analyze_job_description, _extract_skills, _clean_text
from app.utils.cache import cache
from app.core.config import settings
from app.core.logging_config import logger

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume_endpoint(
    file: UploadFile = File(..., description="Resume PDF file"),
    job_id: str = Form(..., description="Job ID to match against"),
    db: AsyncSession = Depends(get_db),
):
    """
    Analyze uploaded resume PDF against a job and return match score.
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Validate file size
    content = await file.read()
    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    if len(content) < 100:
        raise HTTPException(status_code=400, detail="PDF file appears to be empty")

    # Load job from DB
    job_description = ""
    job_skills = []
    try:
        result = await db.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
        if job:
            job_description = job.full_description or job.short_description or ""
    except Exception as e:
        logger.warning(f"Could not load job {job_id} from DB: {e}")

    # Get NLP-extracted skills (from cache if available)
    nlp_cache_key = f"nlp:{job_id}"
    nlp = await cache.get(nlp_cache_key)
    if nlp:
        job_skills = nlp.get("must_have_skills", []) + nlp.get("good_to_have_skills", [])
    elif job_description:
        nlp = analyze_job_description(job_description)
        job_skills = nlp.get("must_have_skills", []) + nlp.get("good_to_have_skills", [])
        await cache.set(nlp_cache_key, nlp, ttl=3600)
    else:
        # Fallback: try to get job from cache
        job_cache = await cache.get(f"jobs:detail:{job_id}")
        if job_cache:
            job_description = job_cache.get("full_description", "")
            job_nlp = job_cache.get("nlp_analysis", {})
            job_skills = job_nlp.get("must_have_skills", []) + job_nlp.get("good_to_have_skills", [])

    # Analyze resume
    analysis = analyze_resume(content, job_description, job_skills)

    return ResumeAnalysisResponse(**analysis)

