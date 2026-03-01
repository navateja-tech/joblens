import uuid
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.database import get_db
from app.models.job import Job
from app.models.schemas import JobDetailResponse
from app.services.scraper import generate_mock_jobs, generate_jobs_by_location
from app.services.nlp_engine import analyze_job_description
from app.services.jsearch_service import fetch_jsearch_jobs
from app.utils.cache import cache
from app.core.logging_config import logger

router = APIRouter(prefix="/jobs", tags=["jobs"])

# In-memory store: id -> job dict (survives within a server session)
_JOB_STORE: Dict[str, Dict[str, Any]] = {}

# Cache for location-based explore results: location_key -> list of company dicts
_LOCATION_STORE: Dict[str, List[Dict[str, Any]]] = {}



@router.get("/search", response_model=List[JobDetailResponse])
async def search_jobs(
    role: str = Query(..., min_length=2, max_length=100),
    location: str = Query("Remote", max_length=100),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns job listings instantly using mock data.
    Jobs are stored in-memory so detail page always finds them.
    """
    store_key = f"{role.lower()}:{location.lower()}"

    # Check if we already have results for this search (deterministic IDs)
    matching = [j for j in _JOB_STORE.values()
                if j.get("_search_key") == store_key]
    if matching:
        result = matching
    else:
        # 1. Try fetching real jobs via JSearch RapidAPI
        try:
            live_jobs = await fetch_jsearch_jobs(role, location)
        except Exception as e:
            logger.error(f"[Jobs] fetch_jsearch_jobs failed: {e}")
            live_jobs = []

        # 2. Generate mock jobs to pad results (fallback)
        needed_mocks = max(0, 10 - len(live_jobs))
        mock_jobs = generate_mock_jobs(role, location, count=needed_mocks) if needed_mocks > 0 else []

        # Combine real + mock
        combined_jobs = live_jobs + mock_jobs
        
        result = []
        for raw in combined_jobs:
            raw["_search_key"] = store_key
            raw["nlp_analysis"] = None  # computed lazily on detail page
            _JOB_STORE[raw["id"]] = raw  # persist in-memory

            # Also persist to DB (best-effort)
            try:
                existing = await db.execute(
                    select(Job).where(Job.id == raw["id"])
                )
                if not existing.scalar_one_or_none():
                    db.add(Job(
                        id=raw["id"],
                        company_name=raw["company_name"],
                        job_title=raw["job_title"],
                        location=raw.get("location", location),
                        short_description=raw.get("short_description", ""),
                        full_description=raw.get("full_description", ""),
                        source=raw.get("source", "mock"),
                        apply_url=raw.get("apply_url", ""),
                        salary_range=raw.get("salary_range", ""),
                        job_type=raw.get("job_type", "Full-time"),
                    ))
            except Exception:
                pass
            result.append(raw)

        try:
            await db.commit()
        except Exception as e:
            logger.warning(f"DB commit failed (non-critical): {e}")
            await db.rollback()

    offset = (page - 1) * limit
    return result[offset: offset + limit]


@router.get("/by-location")
async def get_jobs_by_location(
    location: str = Query(..., min_length=2, max_length=100),
):
    """
    Returns companies hiring in the given location (India only), each with a list of
    available job roles. No role input required from the user.
    """
    # ── India-only validation ─────────────────────────────────────────
    INDIAN_CITIES = {
        "remote (india)", "bangalore", "hyderabad", "mumbai", "delhi",
        "chennai", "pune", "kolkata", "ahmedabad", "jaipur", "noida",
        "gurgaon", "kochi", "coimbatore", "chandigarh", "indore",
        "bhopal", "nagpur", "surat", "lucknow", "patna",
        "visakhapatnam", "mysore", "vadodara", "thiruvananthapuram",
    }
    if location.lower() not in INDIAN_CITIES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"'{location}' is outside India. "
                "This platform currently supports Indian job markets only. "
                "Please choose an Indian city such as Bangalore, Mumbai, Hyderabad, Delhi, Pune, or 'Remote (India)'."
            ),
        )
    # ─────────────────────────────────────────────────────────────────

    loc_key = location.lower()

    if loc_key in _LOCATION_STORE:
        return _LOCATION_STORE[loc_key]

    # Try live JSearch data first (top 3 pages of tech jobs to get enough companies)
    live_jobs = []
    try:
        from app.services.jsearch_service import fetch_jsearch_jobs
        # A broad query to get various companies hiring in the location
        # Fetch 2 pages to get ~20-30 jobs
        live_jobs = await fetch_jsearch_jobs("IT OR Software", location, num_pages=2)
    except Exception as e:
        logger.error(f"[Jobs] fetch_jsearch_jobs location failed: {e}")

    # Fallback/Pad with mock data
    mock_companies = generate_jobs_by_location(location)
    
    # 1. Group live jobs by company
    live_by_company = {}
    for job in live_jobs:
        company = job["company_name"]
        if company not in live_by_company:
            live_by_company[company] = {
                "company_name": company,
                "location": job["location"],
                "apply_url": job["apply_url"],
                "roles": [],
            }
        # Avoid duplicate titles
        existing_titles = {r["job_title"] for r in live_by_company[company]["roles"]}
        if job["job_title"] not in existing_titles:
            live_by_company[company]["roles"].append({
                "id": job["id"],
                "job_title": job["job_title"],
                "salary_range": job["salary_range"],
                "job_type": job["job_type"],
            })
            
    # 2. Merge mock companies to ensure we have enough data (at least 8 companies)
    merged_companies = list(live_by_company.values())
    merged_names = {c["company_name"].lower() for c in merged_companies}
    
    for mock_company in mock_companies:
        if len(merged_companies) >= 12:
            break # Stop if we have enough companies
        if mock_company["company_name"].lower() not in merged_names:
            merged_companies.append(mock_company)
            merged_names.add(mock_company["company_name"].lower())

    # Sort companies alphabetically
    companies = sorted(merged_companies, key=lambda c: c["company_name"])

    # Also persist every individual job into _JOB_STORE so the detail page works
    # ... include live jobs ...
    for job in live_jobs:
        job_id = job["id"]
        if job_id not in _JOB_STORE:
            job["_search_key"] = f"explore:{loc_key}"
            job["nlp_analysis"] = None
            _JOB_STORE[job_id] = job
            
    # ... include mock jobs inside companies ...
    for company in companies:
        for role in company["roles"]:
            job_id = role["id"]
            if job_id not in _JOB_STORE:
                _JOB_STORE[job_id] = {
                    "id": job_id,
                    "company_name": company["company_name"],
                    "job_title": role["job_title"],
                    "location": company["location"],
                    "short_description": f"{role['job_title']} position at {company['company_name']} in {company['location']}.",
                    "full_description": "",
                    "source": "explore",
                    "apply_url": company["apply_url"],
                    "salary_range": role["salary_range"],
                    "job_type": role["job_type"],
                    "scraped_at": "",
                    "nlp_analysis": None,
                    "_search_key": f"explore:{loc_key}",
                }

    _LOCATION_STORE[loc_key] = companies
    logger.info(f"[by-location] location='{location}' → {len(companies)} companies")
    return companies


@router.get("/{job_id}", response_model=JobDetailResponse)
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get full job details with NLP analysis."""

    # Check in-memory store first (fastest, always fresh)
    if job_id in _JOB_STORE:
        job_dict = dict(_JOB_STORE[job_id])
        # strip internal key
        job_dict.pop("_search_key", None)

        # Compute NLP if not already done
        if not job_dict.get("nlp_analysis"):
            desc = job_dict.get("full_description") or job_dict.get("short_description") or ""
            job_dict["nlp_analysis"] = analyze_job_description(desc)
            # Update store so next request is cached
            _JOB_STORE[job_id]["nlp_analysis"] = job_dict["nlp_analysis"]

        return job_dict

    # Fallback: check DB
    try:
        result = await db.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
    except Exception as e:
        logger.warning(f"DB read failed: {e}")
        job = None

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found. Please search again — job data resets when the server restarts."
        )

    job_dict = job.to_dict()
    nlp = analyze_job_description(job.full_description or job.short_description or "")
    job_dict["nlp_analysis"] = nlp
    # Cache in memory for future requests
    _JOB_STORE[job_id] = {**job_dict, "_search_key": "db"}
    return job_dict
