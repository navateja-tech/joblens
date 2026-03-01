from fastapi import APIRouter, HTTPException, Query
from app.services.nlp_engine import analyze_job_description
from app.utils.cache import cache
from app.core.logging_config import logger

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/nlp")
async def run_nlp_analysis(payload: dict):
    """Run NLP analysis on a provided job description text."""
    description = payload.get("description", "")
    if not description:
        raise HTTPException(status_code=400, detail="description is required")

    cache_key = f"nlp:text:{hash(description[:200])}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    result = analyze_job_description(description)
    await cache.set(cache_key, result, ttl=3600)
    return result


@router.get("/skills")
async def get_skills_list():
    """Return the full list of tracked skills."""
    from app.services.nlp_engine import (
        PROGRAMMING_LANGUAGES, WEB_FRAMEWORKS, DATABASES,
        CLOUD_DEVOPS, DATA_ML, TOOLS_PRACTICES
    )
    return {
        "programming_languages": sorted(PROGRAMMING_LANGUAGES),
        "web_frameworks": sorted(WEB_FRAMEWORKS),
        "databases": sorted(DATABASES),
        "cloud_devops": sorted(CLOUD_DEVOPS),
        "data_ml": sorted(DATA_ML),
        "tools_practices": sorted(TOOLS_PRACTICES),
    }
