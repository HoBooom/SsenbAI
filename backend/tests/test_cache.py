from app.shared import cache


async def test_set_get_roundtrip(fake_redis):
    await cache.set_json(fake_redis, "curriculum", {"a": 1, "한글": [1, 2]}, ttl_sec=60)
    assert await cache.get_json(fake_redis, "curriculum") == {"a": 1, "한글": [1, 2]}


async def test_ttl_is_applied(fake_redis):
    await cache.set_json(fake_redis, "k", "v", ttl_sec=60)
    ttl = await fake_redis.ttl(cache.PREFIX + "k")
    assert 0 < ttl <= 60


async def test_ttl_expiry_deterministic(fake_redis):
    await cache.set_json(fake_redis, "k", "v", ttl_sec=60)
    # fakeredis는 시간 조작 대신 만료를 직접 시뮬레이션: 키 삭제 후 miss 확인
    await fake_redis.delete(cache.PREFIX + "k")
    assert await cache.get_json(fake_redis, "k") is None


async def test_miss_load_hit_path(fake_redis):
    calls = 0

    async def loader():
        nonlocal calls
        calls += 1
        return {"items": [1, 2, 3]}

    v1 = await cache.get_or_set(fake_redis, "hot", 60, loader)   # miss → 적재
    v2 = await cache.get_or_set(fake_redis, "hot", 60, loader)   # hit
    assert v1 == v2 == {"items": [1, 2, 3]}
    assert calls == 1


async def test_invalidate(fake_redis):
    await cache.set_json(fake_redis, "k", 1, ttl_sec=60)
    await cache.invalidate(fake_redis, "k")
    assert await cache.get_json(fake_redis, "k") is None
