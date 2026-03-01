import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


def _get_db_url() -> str:
    url = settings.DATABASE_URL
    # If postgres URL but no postgres running, use SQLite instead
    if url.startswith("postgresql"):
        sqlite_path = os.path.join(os.path.dirname(__file__), "..", "..", "jobs.db")
        sqlite_path = os.path.abspath(sqlite_path)
        return f"sqlite+aiosqlite:///{sqlite_path}"
    return url


_DB_URL = _get_db_url()
_is_sqlite = _DB_URL.startswith("sqlite")

# SQLite needs different pool settings
_engine_kwargs = dict(echo=settings.DEBUG)
if not _is_sqlite:
    _engine_kwargs.update(pool_pre_ping=True, pool_size=10, max_overflow=20)
else:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_async_engine(_DB_URL, **_engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
