"""고정 윈도 레이트리밋 (INCR + EXPIRE, 키 규약: ssenbai:rl:<scope>)."""

from redis.asyncio import Redis

PREFIX = "ssenbai:rl:"


async def check(redis: Redis, scope: str, limit: int, window_sec: int) -> bool:
    """윈도 내 호출을 1 증가시키고 허용 여부를 반환한다. True=허용."""
    key = PREFIX + scope
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window_sec)
    return count <= limit
