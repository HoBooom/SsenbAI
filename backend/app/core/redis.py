from redis.asyncio import Redis, from_url

from app.core.config import get_settings

_client: Redis | None = None


def get_redis() -> Redis:
    global _client
    if _client is None:
        _client = from_url(get_settings().redis_url, decode_responses=True)
    return _client


def set_redis(client: Redis) -> None:
    """테스트에서 fakeredis 주입용."""
    global _client
    _client = client


async def redis_healthy() -> bool:
    try:
        return bool(await get_redis().ping())
    except Exception:
        return False
