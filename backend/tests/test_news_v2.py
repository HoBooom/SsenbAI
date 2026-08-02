"""F-NEWS-001: news.v2 공개 계약, DB 불변식, canonical 시드 왕복."""

from __future__ import annotations

import copy
from datetime import date

import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from app.domains.ops.models import NewsItem
from scripts.seed import public_news_doc, seed_news
from tests.app_fixtures import client, db_session, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

PUBLIC_KEYS = {
    "id",
    "week_start",
    "rank",
    "tags",
    "title",
    "tldr",
    "source_name",
    "original_url",
    "source_published_at",
}


def _valid_row(suffix: str, **overrides) -> NewsItem:
    values = {
        "news_key": f"constraint-{suffix}",
        "week_start": date(2030, 1, 7),  # Monday
        "rank": 1,
        "tags": ["AI 기술"],
        "title": "검증용 뉴스",
        "tldr": ["첫째", "둘째", "셋째"],
        "source_name": "SsenbAI Test",
        "original_url": f"https://example.com/{suffix}",
        "source_published_at": date(2030, 1, 7),
    }
    values.update(overrides)
    return NewsItem(**values)


async def test_news_v2_exact_public_shape_and_order(client, seeded):
    response = await client.get("/news")
    assert response.status_code == 200
    doc = response.json()

    assert doc == public_news_doc(seeded["news"])
    assert doc["schema_version"] == "news.v2"
    assert len(doc["items"]) == 50
    assert all(set(item) == PUBLIC_KEYS for item in doc["items"])
    assert all(3 <= len(item["tldr"]) <= 5 for item in doc["items"])
    assert {len(item["tldr"]) for item in doc["items"]} == {3, 4}
    assert all("evidence_urls" not in item for item in doc["items"])

    order = [(item["week_start"], item["rank"]) for item in doc["items"]]
    expected_order = sorted(order, key=lambda value: (value[0], -value[1]), reverse=True)
    assert order == expected_order


async def test_news_v2_empty_state_uses_same_wrapper(client, db_session, seeded):
    await db_session.execute(delete(NewsItem))
    await db_session.commit()

    response = await client.get("/news")
    assert response.status_code == 200
    assert response.json() == {"schema_version": "news.v2", "items": []}


@pytest.mark.parametrize(
    ("suffix", "overrides"),
    [
        ("rank-zero", {"rank": 0}),
        ("rank-eleven", {"rank": 11}),
        ("tags-empty", {"tags": []}),
        ("tags-five", {"tags": ["a", "b", "c", "d", "e"]}),
        ("tldr-two", {"tldr": ["첫째", "둘째"]}),
        ("tldr-six", {"tldr": ["1", "2", "3", "4", "5", "6"]}),
        ("http-url", {"original_url": "http://example.com/not-https"}),
        ("not-monday", {"week_start": date(2030, 1, 8)}),
        ("before-week", {"source_published_at": date(2030, 1, 6)}),
        ("after-week", {"source_published_at": date(2030, 1, 14)}),
    ],
)
async def test_news_db_check_constraints(db_session, suffix, overrides):
    db_session.add(_valid_row(suffix, **overrides))
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


async def test_news_db_unique_original_url(db_session):
    url = "https://example.com/duplicate-original"
    db_session.add_all(
        [
            _valid_row("url-a", original_url=url, rank=1),
            _valid_row("url-b", original_url=url, rank=2),
        ]
    )
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


async def test_news_db_unique_week_and_rank(db_session):
    db_session.add_all(
        [
            _valid_row("week-rank-a", rank=3),
            _valid_row("week-rank-b", rank=3),
        ]
    )
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


async def test_news_seed_is_idempotent_prunes_legacy_and_roundtrips(
    client, db_session, fixtures, seeded
):
    db_session.add(_valid_row("legacy-orphan", rank=10))
    await db_session.commit()

    await seed_news(db_session, fixtures["news"])
    await db_session.commit()
    await seed_news(db_session, fixtures["news"])
    await db_session.commit()

    count = await db_session.scalar(select(func.count()).select_from(NewsItem))
    orphan = await db_session.scalar(
        select(NewsItem).where(NewsItem.news_key == "constraint-legacy-orphan")
    )
    assert count == len(fixtures["news"]["items"]) == 50
    assert orphan is None

    response = await client.get("/news")
    assert response.status_code == 200
    assert response.json() == public_news_doc(fixtures["news"])
    assert not hasattr((await db_session.scalars(select(NewsItem))).first(), "evidence_urls")


def test_canonical_seed_rejects_incomplete_week(fixtures):
    invalid = copy.deepcopy(fixtures["news"])
    invalid["items"].pop()
    with pytest.raises(ValueError, match="주차당 정확히 10건"):
        public_news_doc(invalid)


def test_canonical_seed_rejects_tag_coverage_shortfall(fixtures):
    invalid = copy.deepcopy(fixtures["news"])
    week_start = invalid["items"][0]["week_start"]
    for item in invalid["items"]:
        if item["week_start"] != week_start or "GitHub" not in item["tags"]:
            continue
        item["tags"] = [tag for tag in item["tags"] if tag != "GitHub"]
        if not item["tags"]:
            item["tags"] = ["산업"]
    with pytest.raises(ValueError, match="필수 태그 부족"):
        public_news_doc(invalid)


def test_canonical_seed_rejects_unknown_tag_and_long_tldr(fixtures):
    unknown_tag = copy.deepcopy(fixtures["news"])
    unknown_tag["items"][0]["tags"] = ["미등록 태그"]
    with pytest.raises(ValueError, match="허용되지 않은 news tag"):
        public_news_doc(unknown_tag)

    long_tldr = copy.deepcopy(fixtures["news"])
    long_tldr["items"][0]["tldr"][0] = "가" * 121
    with pytest.raises(ValueError, match="120자 이하"):
        public_news_doc(long_tldr)


def test_canonical_seed_requires_matching_https_evidence_urls(fixtures):
    wrong_count = copy.deepcopy(fixtures["news"])
    wrong_count["items"][0]["evidence_urls"] = ["https://example.com/one"]
    with pytest.raises(ValueError, match="TLDR과 같은 개수"):
        public_news_doc(wrong_count)

    non_https = copy.deepcopy(fixtures["news"])
    non_https["items"][0]["evidence_urls"][0] = "http://example.com/insecure"
    with pytest.raises(ValueError, match="절대 HTTPS URL"):
        public_news_doc(non_https)
