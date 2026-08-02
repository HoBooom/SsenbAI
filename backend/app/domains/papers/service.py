"""Paper 경향 스냅샷 조회.

학습자 read path는 이 모듈과 PostgreSQL만 사용한다. OpenAlex/Crossref/원문 서버 호출은
의도적으로 scripts/papers_openalex.py에 격리한다. 기본 공개 경로는 published만, 명시적
로컬 검수 플래그에서는 in_review/approved까지 같은 검증을 거쳐 반환한다.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.papers.models import (
    Paper,
    PaperIssue,
    PaperIssueItem,
    PaperPeriodRanking,
    PaperPublication,
)
from app.domains.papers.schemas import PaperTrendResponse
from app.shared.errors import ApiError

PaperPeriod = Literal["week", "month", "year"]
_STATUS_ORDER = {"draft": 0, "in_review": 1, "approved": 2, "published": 3}


@dataclass(frozen=True)
class PaperQuery:
    period: PaperPeriod
    year: int | None
    month: int | None
    week: int | None
    ranking_version: int | None
    page: int
    page_size: int


def validate_query(
    *,
    period: str,
    year: int | None,
    month: int | None,
    week: int | None,
    ranking_version: int | None,
    page: int,
    page_size: int | None,
) -> PaperQuery:
    """api-spec §8.1의 기간/페이지 조합을 명시적 에러 코드로 검증한다."""
    if period not in {"week", "month", "year"}:
        raise ApiError(422, "INVALID_PAPER_PERIOD", "period는 week, month, year 중 하나여야 합니다.")

    if page < 1:
        raise ApiError(422, "INVALID_PAGINATION", "page는 1 이상이어야 합니다.")

    if period == "week":
        if month is not None or ranking_version is not None or (year is None) != (week is None):
            raise ApiError(
                422,
                "INVALID_PAPER_PERIOD",
                "week 조회는 year와 week를 함께 주거나 둘 다 생략해야 합니다.",
            )
        if year is not None and year < 2026:
            raise ApiError(422, "INVALID_PAPER_PERIOD", "Paper 공개 기간은 2026년부터입니다.")
        if week is not None:
            try:
                date.fromisocalendar(year, week, 1)  # type: ignore[arg-type]
            except ValueError as exc:
                raise ApiError(422, "INVALID_PAPER_PERIOD", "유효하지 않은 ISO 주차입니다.") from exc
        resolved_size = 5 if page_size is None else page_size
        if page != 1 or resolved_size != 5:
            raise ApiError(
                422,
                "INVALID_PAGINATION",
                "week 조회는 page=1, page_size=5로 고정됩니다.",
            )
        return PaperQuery("week", year, None, week, None, 1, 5)

    if year is None or year < 2026:
        raise ApiError(422, "INVALID_PAPER_PERIOD", "month/year 조회에는 2026 이상의 year가 필요합니다.")
    if week is not None:
        raise ApiError(422, "INVALID_PAPER_PERIOD", "month/year 조회에는 week를 사용할 수 없습니다.")
    if ranking_version is not None and ranking_version < 1:
        raise ApiError(422, "INVALID_PAPER_PERIOD", "ranking_version은 1 이상이어야 합니다.")
    if period == "month":
        if month is None or not 1 <= month <= 12:
            raise ApiError(422, "INVALID_PAPER_PERIOD", "month 조회에는 1..12의 month가 필요합니다.")
    elif month is not None:
        raise ApiError(422, "INVALID_PAPER_PERIOD", "year 조회에는 month를 사용할 수 없습니다.")

    resolved_size = 20 if page_size is None else page_size
    if not 1 <= resolved_size <= 100:
        raise ApiError(422, "INVALID_PAGINATION", "page_size는 1..100이어야 합니다.")
    return PaperQuery(period, year, month, None, ranking_version, page, resolved_size)  # type: ignore[arg-type]


def _identifiers(paper: Paper) -> dict:
    result = {"doi": None, "openalex_id": None, "arxiv_id": None}
    for identifier in paper.identifiers:
        key = "doi" if identifier.identifier_type == "doi" else f"{identifier.identifier_type}_id"
        if key in result:
            result[key] = identifier.normalized_value
    return result


def _primary_publication(paper: Paper) -> dict:
    rows = [publication for publication in paper.publications if publication.is_primary]
    if len(rows) != 1:
        raise ApiError(
            422,
            "PAPER_CONTENT_INVALID",
            f"{paper.paper_key}: primary_publication은 정확히 하나여야 합니다.",
        )
    publication = rows[0]
    return {
        "publication_type": publication.publication_type,
        "review_status": publication.review_status,
        "venue": publication.venue_name,
        "publisher": publication.publisher_name,
        "publication_date": publication.publication_date,
        "doi": (
            publication.doi_identifier.normalized_value
            if publication.doi_identifier is not None
            else None
        ),
        "landing_url": publication.landing_url,
        "landing_url_kind": publication.landing_url_kind,
        "access_status": publication.access_status,
        "license_code": publication.license_code,
        "license_url": publication.license_url,
        "license_checked_at": publication.license_checked_at,
        "metadata_source": publication.metadata_source,
        "metadata_checked_at": publication.metadata_checked_at,
        "review_evidence_url": publication.review_evidence_url,
    }


def _alternate_links(paper: Paper) -> list[dict]:
    return [
        {
            "kind": link.link_kind,
            "label": link.label,
            "url": link.url,
            "access_status": link.access_status,
            "license_code": link.license_code,
            "license_url": link.license_url,
            "license_checked_at": link.license_checked_at,
        }
        for link in sorted(paper.links, key=lambda row: (row.link_kind, row.url))
    ]


def _base_item(item: PaperIssueItem, issue: PaperIssue, paper: Paper) -> dict:
    return {
        "id": paper.paper_key,
        "title": paper.title,
        "title_ko": paper.title_ko,
        "authors": paper.authors,
        "paper_published_at": paper.first_public_at,
        "identifiers": _identifiers(paper),
        "primary_publication": _primary_publication(paper),
        "alternate_links": _alternate_links(paper),
        "issue_key": issue.issue_key,
        "weekly_rank": item.weekly_rank,
        "weekly_rationale": item.weekly_rationale,
        "tldr": item.tldr_lines,
        "related_lesson": item.related_lesson,
    }


def _visible_statuses(include_in_review: bool) -> tuple[str, ...]:
    if include_in_review:
        return ("in_review", "approved", "published")
    return ("published",)


def _week_updated_at(
    issue: PaperIssue, rows: list[tuple[PaperIssueItem, Paper]]
) -> datetime:
    if issue.published_at is not None:
        return issue.published_at
    if issue.reviewed_at is not None:
        return issue.reviewed_at
    checked = [
        publication.metadata_checked_at
        for _, paper in rows
        for publication in paper.publications
        if publication.is_primary and publication.metadata_checked_at is not None
    ]
    if not checked:
        raise ApiError(409, "PAPER_ISSUE_INCOMPLETE", "검수 중 Paper 이슈의 갱신 시각이 없습니다.")
    return max(checked)


async def _get_week(
    db: AsyncSession, query: PaperQuery, *, include_in_review: bool
) -> PaperTrendResponse:
    issue_stmt = select(PaperIssue).where(
        PaperIssue.status.in_(_visible_statuses(include_in_review)),
        PaperIssue.deleted_at.is_(None),
    )
    if query.year is None:
        issue_stmt = issue_stmt.order_by(PaperIssue.window_start.desc()).limit(1)
    else:
        issue_stmt = issue_stmt.where(
            PaperIssue.iso_year == query.year, PaperIssue.iso_week == query.week
        )
    issue = await db.scalar(issue_stmt)
    if issue is None:
        raise ApiError(404, "PAPER_PERIOD_NOT_FOUND", "조회 가능한 주간 Paper 이슈가 없습니다.")

    rows = (
        await db.execute(
            select(PaperIssueItem, Paper)
            .join(Paper, Paper.id == PaperIssueItem.paper_id)
            .options(
                selectinload(Paper.identifiers),
                selectinload(Paper.publications).selectinload(
                    PaperPublication.doi_identifier
                ),
                selectinload(Paper.links),
            )
            .where(
                PaperIssueItem.issue_id == issue.id,
                Paper.identity_status == "active",
            )
            .order_by(PaperIssueItem.weekly_rank)
        )
    ).all()
    if len(rows) != 5 or [row[0].weekly_rank for row in rows] != [1, 2, 3, 4, 5]:
        raise ApiError(409, "PAPER_ISSUE_INCOMPLETE", "발행된 주간 이슈의 Top 5가 불완전합니다.")

    items = []
    for item, paper in rows:
        doc = _base_item(item, issue, paper)
        doc.update({"period_rank": None, "ranking_basis": None})
        items.append(doc)
    return PaperTrendResponse.model_validate(
        {
            "schema_version": "paper-trends.v2",
            "content_status": issue.status,
            "period": "week",
            "period_key": issue.issue_key,
            "range": {"start": issue.window_start, "end": issue.window_end},
            "ranking_version": None,
            "ranking_as_of": None,
            "items": items,
            "total": 5,
            "page": 1,
            "page_size": 5,
            "updated_at": _week_updated_at(issue, rows),
        }
    )


def _period_range(query: PaperQuery) -> tuple[date, date, str]:
    assert query.year is not None
    if query.period == "month":
        assert query.month is not None
        end_day = calendar.monthrange(query.year, query.month)[1]
        return (
            date(query.year, query.month, 1),
            date(query.year, query.month, end_day),
            f"{query.year:04d}-{query.month:02d}",
        )
    return date(query.year, 1, 1), date(query.year, 12, 31), f"{query.year:04d}"


@dataclass(frozen=True)
class PeriodSnapshot:
    version: int
    period_end: date
    ranking_as_of: date
    status: str
    updated_at: datetime
    rows: tuple[tuple[PaperPeriodRanking, PaperIssueItem, PaperIssue, Paper], ...]


async def _complete_period_snapshot(
    db: AsyncSession,
    *,
    period: str,
    period_start: date,
    expected_end: date,
    version: int,
    include_in_review: bool,
) -> PeriodSnapshot | None:
    """버전 전체가 같은 상태인 완전한 스냅샷일 때만 반환한다.

    status 필터를 SQL에 먼저 걸지 않는 것이 핵심이다. 일부 row만 다른 상태인 묶음은
    전체 rows를 본 뒤 거부하며, rank/metadata/대상 집합을 검증한 후에만 pagination한다.
    """
    rows = tuple(
        (
            await db.execute(
                select(PaperPeriodRanking, PaperIssueItem, PaperIssue, Paper)
                .join(PaperIssueItem, PaperIssueItem.id == PaperPeriodRanking.paper_issue_item_id)
                .join(PaperIssue, PaperIssue.id == PaperIssueItem.issue_id)
                .join(Paper, Paper.id == PaperIssueItem.paper_id)
                .options(
                    selectinload(Paper.identifiers),
                    selectinload(Paper.publications).selectinload(
                        PaperPublication.doi_identifier
                    ),
                    selectinload(Paper.links),
                )
                .where(
                    PaperPeriodRanking.period_type == period,
                    PaperPeriodRanking.period_start == period_start,
                    PaperPeriodRanking.content_version == version,
                    Paper.identity_status == "active",
                )
                .order_by(PaperPeriodRanking.rank_position)
            )
        ).all()
    )
    if not rows:
        return None

    group_metadata = {
        (
            ranking.period_end,
            ranking.ranking_as_of,
            ranking.status,
            ranking.published_at,
            ranking.ranking_policy_version,
        )
        for ranking, _, _, _ in rows
    }
    if len(group_metadata) != 1:
        return None
    period_end, ranking_as_of, status, published_at, policy_version = next(
        iter(group_metadata)
    )
    if (
        status not in _visible_statuses(include_in_review)
        or period_end != expected_end
        or policy_version not in {"paper-rank.v1", "paper-rank.v2"}
    ):
        return None
    updated_at = published_at or max(
        ranking.citation_checked_at for ranking, _, _, _ in rows
    )
    if ranking_as_of > updated_at.date():
        return None

    if status == "published":
        if published_at is None or any(
            ranking.reviewed_by is None
            or issue.status != "published"
            or issue.deleted_at is not None
            or issue.published_at is None
            for ranking, _, issue, _ in rows
        ):
            return None
    elif any(
        issue.deleted_at is not None
        or _STATUS_ORDER.get(issue.status, -1) < _STATUS_ORDER[status]
        or (
            status == "approved"
            and (ranking.reviewed_by is None or issue.reviewed_at is None)
        )
        for ranking, _, issue, _ in rows
    ):
        return None

    ranks = [ranking.rank_position for ranking, _, _, _ in rows]
    if ranks != list(range(1, len(rows) + 1)):
        return None
    actual_item_ids = {item.id for _, item, _, _ in rows}
    if len(actual_item_ids) != len(rows):
        return None
    if any(
        paper.first_public_at is None
        or not period_start <= paper.first_public_at <= period_end
        or paper.first_public_at > ranking_as_of
        or (
            status == "published"
            and published_at is not None
            and issue.published_at is not None
            and issue.published_at > published_at
        )
        for _, _, issue, paper in rows
    ):
        return None

    eligible_statuses = tuple(
        candidate
        for candidate in _visible_statuses(include_in_review)
        if _STATUS_ORDER[candidate] >= _STATUS_ORDER[status]
    )
    expected_filters = [
        PaperIssue.status.in_(eligible_statuses),
        PaperIssue.deleted_at.is_(None),
        Paper.identity_status == "active",
        Paper.first_public_at.is_not(None),
        Paper.first_public_at >= period_start,
        Paper.first_public_at <= period_end,
        Paper.first_public_at <= ranking_as_of,
    ]
    if status == "published":
        expected_filters.extend(
            [
                PaperIssue.published_at.is_not(None),
                PaperIssue.published_at <= published_at,
            ]
        )
    expected_item_ids = set(
        (
            await db.scalars(
                select(PaperIssueItem.id)
                .join(PaperIssue, PaperIssue.id == PaperIssueItem.issue_id)
                .join(Paper, Paper.id == PaperIssueItem.paper_id)
                .where(*expected_filters)
            )
        ).all()
    )
    if actual_item_ids != expected_item_ids:
        return None
    return PeriodSnapshot(
        version=version,
        period_end=period_end,
        ranking_as_of=ranking_as_of,
        status=status,
        updated_at=updated_at,
        rows=rows,
    )


async def _get_period(
    db: AsyncSession, query: PaperQuery, *, include_in_review: bool
) -> PaperTrendResponse:
    period_start, expected_end, period_key = _period_range(query)
    if query.ranking_version is None:
        versions = list(
            (
                await db.scalars(
                    select(PaperPeriodRanking.content_version)
                    .where(
                        PaperPeriodRanking.period_type == query.period,
                        PaperPeriodRanking.period_start == period_start,
                    )
                    .distinct()
                    .order_by(PaperPeriodRanking.content_version.desc())
                )
            ).all()
        )
    else:
        versions = [query.ranking_version]

    snapshot = None
    for version in versions:
        snapshot = await _complete_period_snapshot(
            db,
            period=query.period,
            period_start=period_start,
            expected_end=expected_end,
            version=version,
            include_in_review=include_in_review,
        )
        if snapshot is not None:
            break
    if snapshot is None:
        raise ApiError(404, "PAPER_PERIOD_NOT_FOUND", "조회 가능한 완전한 Paper 순위 스냅샷이 없습니다.")

    total = len(snapshot.rows)
    page_start = (query.page - 1) * query.page_size
    rows = snapshot.rows[page_start : page_start + query.page_size]

    items = []
    for ranking, issue_item, issue, paper in rows:
        doc = _base_item(issue_item, issue, paper)
        doc.update(
            {
                "period_rank": ranking.rank_position,
                "ranking_basis": {
                    "citation_count": ranking.citation_count,
                    "metrics_source": ranking.metrics_source,
                    "citation_checked_at": ranking.citation_checked_at,
                    "venue_tier": ranking.venue_tier,
                    "venue_score": float(ranking.venue_score),
                    "influence_score": float(ranking.influence_score),
                    "editorial_score": float(ranking.editorial_score),
                    "total_score": float(ranking.total_score),
                    "policy_version": ranking.ranking_policy_version,
                    "rationale": ranking.rationale,
                },
            }
        )
        items.append(doc)

    return PaperTrendResponse.model_validate(
        {
            "schema_version": "paper-trends.v2",
            "content_status": snapshot.status,
            "period": query.period,
            "period_key": period_key,
            "range": {"start": period_start, "end": snapshot.period_end},
            "ranking_version": snapshot.version,
            "ranking_as_of": snapshot.ranking_as_of,
            "items": items,
            "total": total,
            "page": query.page,
            "page_size": query.page_size,
            "updated_at": snapshot.updated_at,
        }
    )


async def get_papers(
    db: AsyncSession,
    query: PaperQuery,
    *,
    include_in_review: bool = False,
) -> PaperTrendResponse:
    if query.period == "week":
        return await _get_week(db, query, include_in_review=include_in_review)
    return await _get_period(db, query, include_in_review=include_in_review)
