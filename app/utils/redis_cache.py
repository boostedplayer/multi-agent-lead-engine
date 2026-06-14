import redis.asyncio as aioredis
from typing import Optional
from app.config import settings

_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _client
    if _client is None:
        _client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client


async def get_cached(key: str) -> Optional[str]:
    try:
        r = await get_redis()
        return await r.get(key)
    except Exception:
        return None


async def set_cached(key: str, value: str, ttl: int = None) -> None:
    try:
        r = await get_redis()
        await r.setex(key, ttl or settings.CACHE_TTL, value)
    except Exception:
        pass
