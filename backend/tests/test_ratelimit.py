from app.shared import ratelimit


async def test_allows_up_to_limit(fake_redis):
    results = [await ratelimit.check(fake_redis, "login:1.2.3.4", limit=3, window_sec=60) for _ in range(5)]
    assert results == [True, True, True, False, False]


async def test_window_expiry_resets(fake_redis):
    assert await ratelimit.check(fake_redis, "s", limit=1, window_sec=60)
    assert not await ratelimit.check(fake_redis, "s", limit=1, window_sec=60)
    await fake_redis.delete(ratelimit.PREFIX + "s")  # 윈도 만료 시뮬레이션
    assert await ratelimit.check(fake_redis, "s", limit=1, window_sec=60)


async def test_scopes_are_independent(fake_redis):
    assert await ratelimit.check(fake_redis, "a", limit=1, window_sec=60)
    assert await ratelimit.check(fake_redis, "b", limit=1, window_sec=60)
