from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # App
    APP_NAME: str = "JobLens"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-in-production"

    # Database
    POSTGRES_USER: str = "jobuser"
    POSTGRES_PASSWORD: str = "jobpassword"
    POSTGRES_DB: str = "jobdb"
    DATABASE_URL: str = "postgresql+asyncpg://jobuser:jobpassword@localhost:5432/jobdb"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    # Scraper
    SCRAPER_DELAY_SECONDS: float = 2.0
    MAX_JOBS_PER_SOURCE: int = 20
    HEADLESS_BROWSER: bool = True

    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 10

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    # NLP
    SPACY_MODEL: str = "en_core_web_sm"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 30

    # API Keys
    RAPIDAPI_KEY: str = ""
    GEMINI_API_KEY: str = ""

    class Config:
        env_file = [".env", "../.env"]
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
