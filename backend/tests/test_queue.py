from app.shared import queue


async def test_enqueue_and_read(fake_redis):
    id1 = await queue.enqueue(fake_redis, "jobs", {"kind": "export", "n": 1})
    id2 = await queue.enqueue(fake_redis, "jobs", {"kind": "export", "n": 2})
    assert id1 < id2

    batch = await queue.read_batch(fake_redis, "jobs")
    assert [p["n"] for _, p in batch] == [1, 2]


async def test_read_after_cursor(fake_redis):
    id1 = await queue.enqueue(fake_redis, "jobs", {"n": 1})
    await queue.enqueue(fake_redis, "jobs", {"n": 2})

    batch = await queue.read_batch(fake_redis, "jobs", last_id=id1)
    assert [p["n"] for _, p in batch] == [2]


async def test_queue_length(fake_redis):
    assert await queue.queue_length(fake_redis, "jobs") == 0
    await queue.enqueue(fake_redis, "jobs", {"n": 1})
    assert await queue.queue_length(fake_redis, "jobs") == 1
