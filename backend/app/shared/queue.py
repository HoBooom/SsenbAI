"""Redis Streams 기반 최소 비동기 작업 큐 래퍼 (키 규약: ssenbai:queue:<stream>).

[MVP] 생산/소비 프리미티브만 제공한다 — 상시 소비 워커는 후속 기능에서 이 래퍼를 사용.
"""

import json
from typing import Any

from redis.asyncio import Redis

PREFIX = "ssenbai:queue:"


def _stream(name: str) -> str:
    return name if name.startswith(PREFIX) else PREFIX + name


async def enqueue(redis: Redis, stream: str, payload: dict[str, Any]) -> str:
    """작업 1건 적재. 반환값은 stream 엔트리 id."""
    return await redis.xadd(_stream(stream), {"payload": json.dumps(payload, ensure_ascii=False)})


async def read_batch(
    redis: Redis, stream: str, last_id: str = "0-0", count: int = 10
) -> list[tuple[str, dict[str, Any]]]:
    """last_id 이후 엔트리를 [(entry_id, payload)]로 반환(비차단)."""
    entries = await redis.xrange(_stream(stream), min=f"({last_id}" if last_id != "0-0" else "-", count=count)
    return [(entry_id, json.loads(fields["payload"])) for entry_id, fields in entries]


async def queue_length(redis: Redis, stream: str) -> int:
    return await redis.xlen(_stream(stream))
