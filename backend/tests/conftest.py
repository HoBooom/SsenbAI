import pytest
from fakeredis import FakeAsyncRedis


@pytest.fixture
async def fake_redis():
    client = FakeAsyncRedis(decode_responses=True)
    yield client
    await client.flushall()
    await client.aclose()
