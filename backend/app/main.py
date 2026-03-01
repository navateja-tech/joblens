import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging_config import logger
from app.database.database import init_db
from app.routers import jobs, analysis, resume, chat
from app.utils.cache import cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🚀 JobLens starting up...")
    try:
        await init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.warning(f"⚠️ Database init warning (may retry): {e}")
    yield
    logger.info("🔌 Shutting down...")
    await cache.close()


app = FastAPI(
    title="JobLens",
    description="Search, analyze, and match jobs with AI-powered NLP and resume analysis.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request Logging Middleware ───────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = (time.time() - start) * 1000
    logger.info(
        f"{request.method} {request.url.path} → {response.status_code} ({duration:.1f}ms)"
    )
    return response


# ─── Rate Limit Middleware (simple in-memory) ─────────
_request_counts: dict = {}

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    current_minute = int(time.time() / 60)
    key = f"{client_ip}:{current_minute}"

    _request_counts[key] = _request_counts.get(key, 0) + 1
    # Clean old entries
    old_keys = [k for k in _request_counts if int(k.split(":")[-1]) < current_minute - 1]
    for k in old_keys:
        del _request_counts[k]

    if _request_counts[key] > settings.RATE_LIMIT_PER_MINUTE:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Please slow down."},
        )
    return await call_next(request)


# ─── Routers ─────────────────────────────────────────
app.include_router(jobs.router)
app.include_router(analysis.router)
app.include_router(resume.router)
app.include_router(chat.router)


# ─── Health Check ────────────────────────────────────
@app.get("/health", tags=["system"])
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
    }


@app.get("/", tags=["system"])
async def root():
    return {
        "message": "JobLens API",
        "docs": "/docs",
        "health": "/health",
    }
