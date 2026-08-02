"""GET /papers 실제 DB↔API wire 계약 검증."""

import copy
from uuid import uuid4

import pytest
from sqlalchemy import delete, select

from app.domains.papers import service
from app.domains.papers.content import PaperContentError, import_paper_content
from app.domains.papers.models import (
    Paper,
    PaperIdentifier,
    PaperIngestionRecord,
    PaperIssue,
    PaperIssueItem,
    PaperPeriodRanking,
    PaperPublication,
)
from tests.app_fixtures import client, db_session, make_user, test_db  # noqa: F401
from tests.paper_factories import month_ranking_doc, weekly_doc, write_catalog

pytestmark = pytest.mark.integration


@pytest.fixture
async def paper_api_seed(db_session, tmp_path):
    await db_session.execute(delete(PaperPeriodRanking))
    await db_session.execute(delete(PaperIssueItem))
    await db_session.execute(delete(PaperIssue))
    await db_session.execute(delete(PaperIngestionRecord))
    await db_session.execute(delete(Paper))
    await db_session.commit()
    actor = await make_user(
        db_session, f"paper-publisher-{uuid4().hex}@ssenbai.dev", role="super_admin"
    )
    catalog = write_catalog(tmp_path, ranking=month_ranking_doc())
    invalidations: list[str] = []

    async def invalidate():
        invalidations.append("/papers")

    result = await import_paper_content(
        db_session, catalog, actor.id, cache_invalidator=invalidate
    )
    await db_session.commit()
    assert result.published_changed is True
    assert invalidations == ["/papers"]
    return catalog, actor, invalidations, invalidate


async def test_week_wire_and_no_store_header(client, paper_api_seed):
    response = await client.get("/papers?period=week&year=2027&week=1")
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    doc = response.json()
    assert doc["schema_version"] == "paper-trends.v2"
    assert doc["content_status"] == "published"
    assert doc["period_key"] == "2027-W01"
    assert doc["page"] == 1 and doc["page_size"] == 5 and doc["total"] == 5
    assert [item["weekly_rank"] for item in doc["items"]] == [1, 2, 3, 4, 5]
    assert all(item["period_rank"] is None for item in doc["items"])
    assert all(item["title_ko"].startswith("논문") for item in doc["items"])
    assert all(len(item["tldr"]) == 4 for item in doc["items"])
    assert all(item["identifiers"]["arxiv_id"] for item in doc["items"])
    assert all(
        item["primary_publication"]["review_status"] == "preprint"
        for item in doc["items"]
    )
    assert all(item["alternate_links"] == [] for item in doc["items"])
    assert "source" not in doc["items"][0]
    assert "abstract" not in doc["items"][0]
    assert doc["updated_at"] == "2027-01-11T00:00:00Z"


async def test_importer_persists_normalized_v2_rows(db_session, paper_api_seed):
    assert len((await db_session.scalars(select(PaperIdentifier))).all()) == 5
    publications = (await db_session.scalars(select(PaperPublication))).all()
    assert len(publications) == 5
    assert all(row.is_primary and row.review_status == "preprint" for row in publications)
    ingestion = (await db_session.scalars(select(PaperIngestionRecord))).all()
    assert len(ingestion) == 5
    assert all("abstract" not in row.metadata_snapshot for row in ingestion)


async def test_month_snapshot_version_and_pagination(client, paper_api_seed):
    response = await client.get(
        "/papers?period=month&year=2027&month=1&ranking_version=1&page=2&page_size=2"
    )
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    doc = response.json()
    assert doc["period_key"] == "2027-01"
    assert doc["content_status"] == "published"
    assert doc["ranking_version"] == 1
    assert doc["ranking_as_of"] == "2027-08-02"
    assert doc["total"] == 5 and doc["page"] == 2 and doc["page_size"] == 2
    assert [item["period_rank"] for item in doc["items"]] == [3, 4]
    assert all(item["ranking_basis"]["policy_version"] == "paper-rank.v1" for item in doc["items"])
    assert doc["updated_at"] == "2027-08-02T00:00:00Z"


async def test_unpublished_issue_is_not_visible(client, db_session, tmp_path, paper_api_seed):
    draft = weekly_doc(
        issue_key="2027-W02", start="2027-01-11", end="2027-01-17", status="in_review"
    )
    for rank, item in enumerate(draft["items"], start=1):
        item["id"] = f"arxiv:2701.1000{rank}"
        item["identifiers"]["arxiv_id"] = f"2701.1000{rank}"
        item["primary_publication"]["landing_url"] = (
            f"https://arxiv.org/abs/2701.1000{rank}"
        )
        item["paper_published_at"] = "2027-01-11"
    catalog = write_catalog(tmp_path / "draft", weekly=draft)
    actor = await make_user(
        db_session, f"paper-author-{uuid4().hex}@ssenbai.dev", role="super_admin"
    )
    await import_paper_content(
        db_session, catalog, actor.id, cache_invalidator=lambda: _noop()
    )
    await db_session.commit()

    response = await client.get("/papers?period=week&year=2027&week=2")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "PAPER_PERIOD_NOT_FOUND"


async def test_review_preview_reads_week_and_month_from_database(
    db_session, tmp_path, paper_api_seed
):
    await db_session.execute(delete(PaperPeriodRanking))
    await db_session.execute(delete(PaperIssueItem))
    await db_session.execute(delete(PaperIssue))
    await db_session.execute(delete(PaperIngestionRecord))
    await db_session.execute(delete(Paper))
    await db_session.commit()
    actor = await make_user(
        db_session, f"paper-review-preview-{uuid4().hex}@ssenbai.dev", role="super_admin"
    )
    catalog = write_catalog(
        tmp_path / "review-preview",
        weekly=weekly_doc(status="in_review"),
        ranking=month_ranking_doc(status="in_review"),
    )
    await import_paper_content(
        db_session, catalog, actor.id, cache_invalidator=lambda: _noop()
    )
    await db_session.commit()

    week_query = service.validate_query(
        period="week",
        year=2027,
        month=None,
        week=1,
        ranking_version=None,
        page=1,
        page_size=5,
    )
    week = await service.get_papers(db_session, week_query, include_in_review=True)
    assert week.content_status == "in_review"
    assert week.period_key == "2027-W01"
    assert len(week.items) == 5

    month_query = service.validate_query(
        period="month",
        year=2027,
        month=1,
        week=None,
        ranking_version=None,
        page=1,
        page_size=20,
    )
    month = await service.get_papers(db_session, month_query, include_in_review=True)
    assert month.content_status == "in_review"
    assert month.ranking_version == 1
    assert len(month.items) == 5


async def _noop() -> None:
    return None


async def test_published_reimport_is_noop_and_payload_change_or_downgrade_is_rejected(
    db_session, tmp_path, paper_api_seed
):
    catalog, actor, invalidations, invalidate = paper_api_seed
    actor_id = actor.id
    ids_before = list(
        (
            await db_session.scalars(
                select(PaperIssueItem.id).order_by(PaperIssueItem.weekly_rank)
            )
        ).all()
    )
    result = await import_paper_content(
        db_session, catalog, actor_id, cache_invalidator=invalidate
    )
    await db_session.commit()
    assert result.mutated is False
    assert result.published_changed is False
    assert invalidations == ["/papers"]
    assert list(
        (
            await db_session.scalars(
                select(PaperIssueItem.id).order_by(PaperIssueItem.weekly_rank)
            )
        ).all()
    ) == ids_before

    changed = weekly_doc()
    changed["items"][0]["tldr"][0] = "발행 후 내용을 몰래 바꾼 문장입니다."
    changed_catalog = write_catalog(tmp_path / "changed", weekly=changed)
    with pytest.raises(PaperContentError, match="동일 payload"):
        await import_paper_content(
            db_session, changed_catalog, actor_id, cache_invalidator=invalidate
        )
    await db_session.rollback()

    downgrade = weekly_doc(status="approved")
    downgrade_catalog = write_catalog(tmp_path / "downgrade", weekly=downgrade)
    with pytest.raises(PaperContentError, match="동일 payload"):
        await import_paper_content(
            db_session, downgrade_catalog, actor_id, cache_invalidator=invalidate
        )
    await db_session.rollback()


async def test_published_ranking_requires_new_version_and_preserves_v1(
    client, db_session, tmp_path, paper_api_seed
):
    _catalog, actor, invalidations, invalidate = paper_api_seed
    v1 = month_ranking_doc(ranking_version=1)
    v2 = month_ranking_doc(ranking_version=2)
    for entry in v2["items"]:
        entry["ranking_basis"]["citation_count"] += 10
    catalog_v2 = write_catalog(tmp_path / "v2", ranking=[v1, v2])
    result = await import_paper_content(
        db_session, catalog_v2, actor.id, cache_invalidator=invalidate
    )
    await db_session.commit()
    assert result.published_changed is True
    assert invalidations == ["/papers", "/papers"]

    latest = await client.get("/papers?period=month&year=2027&month=1")
    assert latest.status_code == 200
    assert latest.json()["ranking_version"] == 2
    old = await client.get(
        "/papers?period=month&year=2027&month=1&ranking_version=1"
    )
    assert old.status_code == 200
    assert old.json()["ranking_version"] == 1

    changed_v1 = copy.deepcopy(v1)
    changed_v1["items"][0]["ranking_basis"]["citation_count"] += 1
    bad_catalog = write_catalog(tmp_path / "bad-v1", ranking=[changed_v1, v2])
    with pytest.raises(PaperContentError, match="새 version"):
        await import_paper_content(
            db_session, bad_catalog, actor.id, cache_invalidator=invalidate
        )
    await db_session.rollback()


async def test_partial_published_version_is_skipped_and_explicit_lookup_is_404(
    client, db_session, paper_api_seed
):
    _catalog, actor, _invalidations, _invalidate = paper_api_seed
    v1_rows = list(
        (
            await db_session.scalars(
                select(PaperPeriodRanking)
                .where(PaperPeriodRanking.content_version == 1)
                .order_by(PaperPeriodRanking.rank_position)
            )
        ).all()
    )
    for index, row in enumerate(v1_rows):
        db_session.add(
            PaperPeriodRanking(
                period_type=row.period_type,
                period_start=row.period_start,
                period_end=row.period_end,
                ranking_as_of=row.ranking_as_of,
                content_version=2,
                status="draft" if index == 0 else "published",
                paper_issue_item_id=row.paper_issue_item_id,
                rank_position=row.rank_position,
                citation_count=row.citation_count,
                metrics_source=row.metrics_source,
                citation_checked_at=row.citation_checked_at,
                venue_tier=row.venue_tier,
                venue_score=row.venue_score,
                influence_score=row.influence_score,
                editorial_score=row.editorial_score,
                total_score=row.total_score,
                ranking_policy_version=row.ranking_policy_version,
                rationale=row.rationale,
                ranked_by=actor.id,
                reviewed_by=actor.id,
                published_at=row.published_at,
            )
        )
    await db_session.commit()

    latest = await client.get("/papers?period=month&year=2027&month=1")
    assert latest.status_code == 200
    assert latest.json()["ranking_version"] == 1
    incomplete = await client.get(
        "/papers?period=month&year=2027&month=1&ranking_version=2"
    )
    assert incomplete.status_code == 404


@pytest.mark.parametrize(
    ("query", "code"),
    [
        ("period=month&year=2027", "INVALID_PAPER_PERIOD"),
        ("period=week&year=2027", "INVALID_PAPER_PERIOD"),
        ("period=week&page=2&page_size=5", "INVALID_PAGINATION"),
        ("period=year&year=2025", "INVALID_PAPER_PERIOD"),
    ],
)
async def test_query_422_codes(client, paper_api_seed, query, code):
    response = await client.get(f"/papers?{query}")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == code
