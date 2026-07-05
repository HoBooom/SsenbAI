"""실 Redis 통합 검증 (docker compose up -d redis 필요): pytest -m integration"""

import time

import pytest
from redis.asyncio import from_url

from app.core.config import get_settings
from app.shared import cache

pytestmark = pytest.mark.integration


@pytest.fixture
async def live_redis():
    client = from_url(get_settings().redis_url, decode_responses=True)
    try:
        await client.ping()
    except Exception:
        pytest.skip("live redis unavailable")
    yield client
    await client.aclose()


async def test_healthcheck(live_redis):
    assert await live_redis.ping()


async def test_cache_hit_under_300ms(live_redis):
    await cache.set_json(live_redis, "latency-probe", {"x": 1}, ttl_sec=30)
    t0 = time.perf_counter()
    value = await cache.get_json(live_redis, "latency-probe")
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert value == {"x": 1}
    assert elapsed_ms < 300, f"cache hit took {elapsed_ms:.1f}ms"


async def test_set_get_ttl(live_redis):
    await cache.set_json(live_redis, "ttl-probe", "v", ttl_sec=2)
    assert await cache.get_json(live_redis, "ttl-probe") == "v"
    ttl = await live_redis.ttl(cache.PREFIX + "ttl-probe")
    assert 0 < ttl <= 2
