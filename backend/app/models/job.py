import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=True)
    short_description: Mapped[str] = mapped_column(Text, nullable=True)
    full_description: Mapped[str] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(100), nullable=True)
    apply_url: Mapped[str] = mapped_column(String(1024), nullable=True)
    salary_range: Mapped[str] = mapped_column(String(255), nullable=True)
    job_type: Mapped[str] = mapped_column(String(100), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "company_name": self.company_name,
            "job_title": self.job_title,
            "location": self.location,
            "short_description": self.short_description,
            "full_description": self.full_description,
            "source": self.source,
            "apply_url": self.apply_url,
            "salary_range": self.salary_range,
            "job_type": self.job_type,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
        }
