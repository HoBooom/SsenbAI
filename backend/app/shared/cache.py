"""범용 핫 조회 캐시 래퍼 (키 규약: ssenbai:cache:<name>).

[MVP] 블록 검증은 결정론이라 결과 캐시가 필요 없다 — 이 모듈은 핫 조회(커리큘럼 등)용.
[향후 고도화] LLM 골든 cache_key 조회/적재는 AI 컴파일러(F-CORE-001)에서 별도 구현.
"""

import json
from collections.abc import Awaitable, Callable
from typing import Any

from redis.asyncio import Redis

PREFIX = "ssenbai:cache:"


def _key(name: str) -> str:
    return name if name.startswith(PREFIX) else PREFIX + name


async def get_json(redis: Redis, name: str) -> Any | None:
    raw = await redis.get(_key(name))
    return None if raw is None else json.loads(raw)


async def set_json(redis: Redis, name: str, value: Any, ttl_sec: int) -> None:
    await redis.set(_key(name), json.dumps(value, ensure_ascii=False), ex=ttl_sec)


async def get_or_set(
    redis: Redis, name: str, ttl_sec: int, loader: Callable[[], Awaitable[Any]]
) -> Any:
    cached = await get_json(redis, name)
    if cached is not None:
        return cached
    value = await loader()
    await set_json(redis, name, value, ttl_sec)
    return value


async def invalidate(redis: Redis, name: str) -> None:
    await redis.delete(_key(name))
