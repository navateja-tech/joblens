import redis.asyncio as aioredis
import json
from typing import Any, Optional
from app.core.config import settings
from app.core.logging_config import logger

# Connection pool with very aggressive timeouts so Redis failures don't block
_POOL: Optional[aioredis.ConnectionPool] = None
_REDIS_AVAILABLE = True  # toggled off after first failure


def _get_pool() -> aioredis.ConnectionPool:
    global _POOL
    if _POOL is None:
        _POOL = aioredis.BlockingConnectionPool.from_url(
            settings.REDIS_URL,
            max_connections=5,
            decode_responses=True,
            socket_connect_timeout=0.3,   # fail fast
            socket_timeout=0.5,
            retry_on_timeout=False,
        )
    return _POOL


class RedisCache:
    _client: Optional[aioredis.Redis] = None

    @classmethod
    def _get_client(cls) -> aioredis.Redis:
        if cls._client is None:
            cls._client = aioredis.Redis(connection_pool=_get_pool())
        return cls._client

    @classmethod
    async def get(cls, key: str) -> Optional[Any]:
        global _REDIS_AVAILABLE
        if not _REDIS_AVAILABLE:
            return None
        try:
            client = cls._get_client()
            value = await client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception:
            _REDIS_AVAILABLE = False
            return None

    @classmethod
    async def set(cls, key: str, value: Any, ttl: int = 300) -> bool:
        global _REDIS_AVAILABLE
        if not _REDIS_AVAILABLE:
            return False
        try:
            client = cls._get_client()
            await client.set(key, json.dumps(value, default=str), ex=ttl)
            return True
        except Exception:
            _REDIS_AVAILABLE = False
            return False

    @classmethod
    async def delete(cls, key: str) -> bool:
        global _REDIS_AVAILABLE
        if not _REDIS_AVAILABLE:
            return False
        try:
            client = cls._get_client()
            await client.delete(key)
            return True
        except Exception:
            return False

    @classmethod
    async def close(cls):
        if cls._client:
            await cls._client.aclose()
            cls._client = None


cache = RedisCache()
