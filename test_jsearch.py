import asyncio
import os
import sys

# Add the backend path to sys.path so we can import app modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from app.services.jsearch_service import fetch_jsearch_jobs

async def test():
    print("Testing JSearch live fetch...")
    try:
        jobs = await fetch_jsearch_jobs("Software Engineer", "Bangalore", 1)
        print(f"Found {len(jobs)} jobs.")
        if jobs:
            print(f"First job: {jobs[0]['job_title']} at {jobs[0]['company_name']}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test())
