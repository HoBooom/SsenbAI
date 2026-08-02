"""콘텐츠 시드 픽스처 — scripts/seed.py 로직을 테스트 DB에 적용 (멱등이라 테스트마다 재실행 안전)."""

import pytest

from scripts.seed import load_fixtures, seed_all


@pytest.fixture(scope="session")
def fixtures():
    return load_fixtures()


@pytest.fixture
async def seeded(db_session, fixtures):
    async def noop_paper_cache_invalidator() -> None:
        return None

    await seed_all(
        db_session,
        fixtures,
        paper_cache_invalidator=noop_paper_cache_invalidator,
    )
    return fixtures
