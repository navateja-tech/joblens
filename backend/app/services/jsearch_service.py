import httpx
import uuid
from typing import List, Dict, Any
from datetime import datetime
from app.core.config import settings
from app.core.logging_config import logger

# JSearch API Documentation: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch

async def fetch_jsearch_jobs(role: str, location: str, num_pages: int = 1) -> List[Dict[str, Any]]:
    """
    Fetch real job listings from JSearch RapidAPI.
    Falls back to empty list on failure so the orchestrator can use mock data.
    """
    if not settings.RAPIDAPI_KEY:
        logger.warning("[JSearch] No RAPIDAPI_KEY configured. Skipping live fetch.")
        return []

    url = "https://jsearch.p.rapidapi.com/search"
    
    # Format query. Example: "Software Engineer in Bangalore, India"
    query = f"{role} in {location}, India"
    
    querystring = {
        "query": query,
        "page": "1",
        "num_pages": str(num_pages),
        "date_posted": "all"
    }

    headers = {
        "x-rapidapi-key": settings.RAPIDAPI_KEY,
        "x-rapidapi-host": "jsearch.p.rapidapi.com"
    }

    logger.info(f"[JSearch] Fetching live jobs for: '{query}'")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=headers, params=querystring)
            
            if response.status_code == 429:
                logger.warning("[JSearch] Rate limit exceeded (429).")
                return []
                
            response.raise_for_status()
            data = response.json()
            
            if "data" not in data or not data["data"]:
                logger.info(f"[JSearch] No jobs found for '{query}'")
                return []
                
            raw_jobs = data["data"]
            logger.info(f"[JSearch] Successfully fetched {len(raw_jobs)} raw jobs")
            
            return _normalize_jsearch_data(raw_jobs, role, location)
            
    except httpx.HTTPStatusError as e:
        logger.error(f"[JSearch] HTTP error {e.response.status_code}: {e.response.text}")
    except Exception as e:
        logger.error(f"[JSearch] Error fetching live data: {e}")
        
    return []

def _normalize_jsearch_data(raw_jobs: List[Dict], default_role: str, default_location: str) -> List[Dict[str, Any]]:
    """Convert JSearch API response fields into our internal Job dict schema."""
    normalized = []
    
    for r in raw_jobs:
        # Provide fallbacks if fields are missing
        company = r.get("employer_name") or "Unknown Company"
        title = r.get("job_title") or default_role
        
        # Location logic: prefer city, fallback to default_location
        loc = default_location
        if r.get("job_city") and r.get("job_state"):
            loc = f"{r['job_city']}, {r['job_state']}"
        elif r.get("job_city"):
            loc = r["job_city"]
            
        # Description
        desc = r.get("job_description") or ""
        short_desc = desc[:300] + "..." if len(desc) > 300 else desc
        
        # Salary logic
        salary = "Not disclosed"
        if r.get("job_min_salary") and r.get("job_max_salary"):
            # e.g., "₹800,000 - ₹1,200,000" if currency is provided, else generic
            cur = r.get("job_salary_currency", "")
            if cur == "USD":
                salary = f"${r['job_min_salary']} - ${r['job_max_salary']}"
            elif cur == "INR":
                salary = f"₹{r['job_min_salary']} - ₹{r['job_max_salary']}"
            else:
                salary = f"{r['job_min_salary']} - {r['job_max_salary']} {cur}"
        
        # Job Type (e.g., FULLTIME -> Full-time)
        raw_type = r.get("job_employment_type", "FULLTIME")
        jtype_map = {
            "FULLTIME": "Full-time",
            "PARTTIME": "Part-time",
            "CONTRACTOR": "Contract",
            "INTERN": "Internship"
        }
        job_type = jtype_map.get(raw_type, raw_type.title())
        
        # Apply URL logic
        apply_url = r.get("job_apply_link")
        if not apply_url:
            # Fallback to Google Search link if JSearch doesn't provide direct apply
            apply_url = r.get("job_google_link", "")

        date_str = r.get("job_posted_at_datetime_utc") or datetime.utcnow().isoformat()
        
        normalized.append({
            "id": str(uuid.uuid4()),
            "company_name": company,
            "job_title": title,
            "location": loc,
            "short_description": short_desc,
            "full_description": desc,
            "source": r.get("job_publisher") or "JSearch",
            "apply_url": apply_url,
            "salary_range": salary,
            "job_type": job_type,
            "scraped_at": date_str,
        })
        
    return normalized
