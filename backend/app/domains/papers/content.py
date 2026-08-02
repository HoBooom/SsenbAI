"""Paper content-as-code 로더·품질 게이트·멱등 DB importer.

원본 경로:
  papers/{year}/{year}-W{ww}.json
  papers/rankings/{month|year}/{period_key}.v{ranking_version}.json

모든 파일을 먼저 검증한 뒤 DB를 변경한다. 공개 read path에서는 이 모듈이나 네트워크를 호출하지 않는다.
"""

from __future__ import annotations

import calendar
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Awaitable, Callable, Iterable
from urllib.parse import quote, urlparse
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy import delete, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.papers.models import (
    Paper,
    PaperIdentifier,
    PaperIngestionRecord,
    PaperIssue,
    PaperIssueItem,
    PaperLink,
    PaperPeriodRanking,
    PaperPublication,
)
from app.domains.papers.schemas import PaperRankingContentDoc, PaperWeeklyContentDoc

_ISSUE_RE = re.compile(r"^(?P<year>\d{4})-W(?P<week>\d{2})$")
_MONTH_RE = re.compile(r"^(?P<year>\d{4})-(?P<month>\d{2})$")
_YEAR_RE = re.compile(r"^(?P<year>\d{4})$")
_PAPER_EPOCH = date(2026, 1, 1)
_SUPPORTED_POLICY_VERSIONS = {"paper-rank.v1", "paper-rank.v2"}
_STATUS_ORDER = {"draft": 0, "in_review": 1, "approved": 2, "published": 3}
_ALLOWED_TRANSITIONS = {
    "draft": {"draft", "in_review"},
    "in_review": {"in_review", "approved"},
    "approved": {"approved", "published"},
    "published": {"published"},
}
PAPERS_CACHE_TAG = "/papers"
PaperCacheInvalidator = Callable[[], Awaitable[None]]


class PaperContentError(RuntimeError):
    """`PAPER_CONTENT_INVALID`에 대응하는 오프라인 import 실패."""


@dataclass(frozen=True)
class PaperContentCatalog:
    weekly: tuple[PaperWeeklyContentDoc, ...]
    rankings: tuple[PaperRankingContentDoc, ...]


@dataclass(frozen=True)
class PaperImportResult:
    mutated: bool
    published_changed: bool
    invalidated_tags: frozenset[str]


def _fail(location: str, message: str) -> None:
    raise PaperContentError(f"{location}: {message}")


def _read_model(path: Path, model_type):
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return model_type.model_validate(raw)
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        raise PaperContentError(f"{path}: 스키마 검증 실패: {exc}") from exc


def expected_week_range(year: int, week: int) -> tuple[date, date]:
    try:
        monday = date.fromisocalendar(year, week, 1)
        sunday = date.fromisocalendar(year, week, 7)
    except ValueError as exc:
        raise PaperContentError(f"{year}-W{week:02d}: 유효하지 않은 ISO 주차") from exc
    return max(monday, _PAPER_EPOCH), sunday


def _expected_period_range(period: str, period_key: str) -> tuple[date, date]:
    match = _MONTH_RE.fullmatch(period_key) if period == "month" else _YEAR_RE.fullmatch(period_key)
    if match is None:
        _fail(period_key, f"{period} period_key 형식 위반")
    year = int(match.group("year"))
    if year < 2026:
        _fail(period_key, "공개 기간 하한은 2026-01-01")
    if period == "month":
        month = int(match.group("month"))
        if not 1 <= month <= 12:
            _fail(period_key, "month는 01..12")
        return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])
    return date(year, 1, 1), date(year, 12, 31)


def _require_https(raw: str, location: str) -> None:
    parsed = urlparse(raw)
    if parsed.scheme != "https" or not parsed.netloc:
        _fail(location, "canonical_url은 HTTPS landing/abstract URL이어야 함")
    lowered_path = parsed.path.lower().rstrip("/")
    if lowered_path.endswith(".pdf") or "/pdf/" in f"{lowered_path}/":
        _fail(location, "PDF 직접 링크 금지; landing/abstract URL을 사용해야 함")


def _require_https_url(raw: str, location: str) -> None:
    parsed = urlparse(raw)
    if parsed.scheme != "https" or not parsed.netloc:
        _fail(location, "HTTPS URL이어야 함")


def _validate_review(status: str, content_version: int, review, location: str) -> None:
    if review.reviewed_at is not None and review.reviewed_at.tzinfo is None:
        _fail(location, "reviewed_at은 timezone 포함 ISO datetime이어야 함")
    if review.published_at is not None and review.published_at.tzinfo is None:
        _fail(location, "published_at은 timezone 포함 ISO datetime이어야 함")
    if status in {"approved", "published"} and review.reviewed_at is None:
        _fail(location, "approved/published에는 review.reviewed_at 필수")
    if status == "published":
        if content_version < 1:
            _fail(location, "published content_version은 1 이상")
        if review.published_at is None:
            _fail(location, "published에는 review.published_at 필수")


def _validate_weekly(
    docs: Iterable[PaperWeeklyContentDoc], paths_by_key: dict[str, Path]
) -> dict[str, tuple[PaperWeeklyContentDoc, object]]:
    papers: dict[str, tuple[PaperWeeklyContentDoc, object]] = {}
    seen_issues: set[str] = set()
    for doc in docs:
        loc = str(paths_by_key[doc.issue_key])
        if doc.issue_key in seen_issues:
            _fail(loc, f"중복 issue_key {doc.issue_key}")
        seen_issues.add(doc.issue_key)
        match = _ISSUE_RE.fullmatch(doc.issue_key)
        if match is None:
            _fail(loc, "issue_key는 YYYY-Www 형식")
        year, week = int(match.group("year")), int(match.group("week"))
        if year < 2026:
            _fail(loc, "공개 기간 하한은 2026-01-01")
        expected_start, expected_end = expected_week_range(year, week)
        if doc.range.start != expected_start or not expected_start <= doc.range.end <= expected_end:
            _fail(
                loc,
                f"주차 range 불일치: expected start {expected_start} and end within {expected_start}..{expected_end}, "
                f"got {doc.range.start}..{doc.range.end}",
            )
        _validate_review(doc.status, doc.content_version, doc.review, loc)
        if len(doc.items) != 5:
            _fail(loc, "주간 이슈는 정확히 5편이어야 함")
        ranks = [item.weekly_rank for item in doc.items]
        if sorted(ranks) != [1, 2, 3, 4, 5] or len(set(ranks)) != 5:
            _fail(loc, "weekly_rank 1..5가 정확히 한 편씩 필요")

        local_ids: set[str] = set()
        for item in doc.items:
            item_loc = f"{loc}#{item.id}"
            if item.id in local_ids or item.id in papers:
                _fail(item_loc, "논문은 주간/전체 이슈에서 중복될 수 없음")
            local_ids.add(item.id)
            if item.paper_published_at < _PAPER_EPOCH:
                _fail(item_loc, "paper_published_at 공개 하한은 2026-01-01")
            if not doc.range.start <= item.paper_published_at <= doc.range.end:
                _fail(item_loc, "paper_published_at이 이슈 수집 창 밖임")
            publication = item.primary_publication
            _require_https(publication.landing_url, f"{item_loc}.primary_publication")
            for link_index, link in enumerate(item.alternate_links):
                _require_https(link.url, f"{item_loc}.alternate_links[{link_index}]")
            if len(item.tldr) != 4 or any(not line.strip() for line in item.tldr):
                _fail(item_loc, "TLDR은 문제·접근·결과·의미 순서의 자체 작성 4단이어야 함")
            papers[item.id] = (doc, item)
    return papers


def _ranking_sort_key(entry, paper_date: date):
    basis = entry.ranking_basis
    # 정책: total_score DESC, 동점 citation_count DESC → published_at DESC → paper_id ASC.
    return (-basis.total_score, -basis.citation_count, -paper_date.toordinal(), entry.paper_id)


def _validate_rankings(
    docs: Iterable[PaperRankingContentDoc],
    weekly_papers: dict[str, tuple[PaperWeeklyContentDoc, object]],
    paths_by_key: dict[tuple[str, str, int], Path],
) -> tuple[PaperRankingContentDoc, ...]:
    docs = tuple(docs)
    latest_versions: dict[tuple[str, str], int] = {}
    versions_by_period: dict[tuple[str, str], set[int]] = {}
    for doc in docs:
        period_key = (doc.period, doc.period_key)
        latest_versions[period_key] = max(
            doc.ranking_version, latest_versions.get(period_key, 0)
        )
        versions_by_period.setdefault(period_key, set()).add(doc.ranking_version)

    for period_key, versions in versions_by_period.items():
        expected = set(range(1, max(versions) + 1))
        if versions != expected:
            _fail(
                f"{period_key[0]}:{period_key[1]}",
                f"ranking_version은 1..N 연속이어야 함: got {sorted(versions)}",
            )

    seen_snapshots: set[tuple[str, str, int]] = set()
    active_docs: list[PaperRankingContentDoc] = []
    for doc in docs:
        loc = str(paths_by_key[(doc.period, doc.period_key, doc.ranking_version)])
        snapshot_key = (doc.period, doc.period_key, doc.ranking_version)
        if snapshot_key in seen_snapshots:
            _fail(loc, f"중복 순위 스냅샷 {snapshot_key}")
        seen_snapshots.add(snapshot_key)
        expected_start, expected_end = _expected_period_range(doc.period, doc.period_key)
        if (doc.range.start, doc.range.end) != (expected_start, expected_end):
            _fail(loc, "period_key와 range가 일치하지 않음")
        if doc.ranking_as_of < doc.range.start:
            _fail(loc, "ranking_as_of는 period_start 이상이어야 함")
        _validate_review(doc.status, doc.ranking_version, doc.review, loc)

        ids = [entry.paper_id for entry in doc.items]
        ranks = [entry.period_rank for entry in doc.items]
        if len(ids) != len(set(ids)):
            _fail(loc, "순위 스냅샷 내 paper_id 중복")
        if sorted(ranks) != list(range(1, len(ranks) + 1)):
            _fail(loc, "period_rank는 중복·공백 없는 1..N이어야 함")

        for entry in doc.items:
            if entry.ranking_basis.policy_version not in _SUPPORTED_POLICY_VERSIONS:
                _fail(
                    f"{loc}#{entry.paper_id}",
                    f"policy_version은 {sorted(_SUPPORTED_POLICY_VERSIONS)} 중 하나여야 함",
                )
            # Pydantic이 점수 0..100과 citation >= 0을 이미 강제한다.
            checked_at = entry.ranking_basis.citation_checked_at
            if checked_at.tzinfo is None:
                _fail(f"{loc}#{entry.paper_id}", "citation_checked_at timezone 필수")

        eligible: set[str] = set()
        minimum_weekly_status = _STATUS_ORDER[doc.status]
        for paper_id, (weekly_doc, item) in weekly_papers.items():
            if (
                _STATUS_ORDER[weekly_doc.status] >= minimum_weekly_status
                and doc.range.start <= item.paper_published_at <= doc.range.end
                and item.paper_published_at <= doc.ranking_as_of
            ):
                eligible.add(paper_id)
        if set(ids) != eligible:
            # 이전 ranking_version은 감사·재현을 위해 파일로 보존한다. 주간 정본이
            # 후속 수집본으로 교체되면 과거 순위의 paper_id는 현재 catalog에 없을 수
            # 있으므로 공통 구조만 검증하고 DB import 대상에서는 제외한다.
            is_latest = doc.ranking_version == latest_versions[(doc.period, doc.period_key)]
            if not is_latest:
                continue
            missing, extra = sorted(eligible - set(ids)), sorted(set(ids) - eligible)
            _fail(
                loc,
                "최신 순위가 해당 lifecycle 이상 주간 선정 전체와 불일치"
                f"(ranking_status={doc.status}, missing={missing}, extra={extra})",
            )

        if all(entry.ranking_basis.policy_version == "paper-rank.v1" for entry in doc.items):
            ranked = sorted(
                doc.items,
                key=lambda entry: _ranking_sort_key(
                    entry, weekly_papers[entry.paper_id][1].paper_published_at
                ),
            )
            expected_order = [entry.paper_id for entry in ranked]
            actual_order = [entry.paper_id for entry in sorted(doc.items, key=lambda x: x.period_rank)]
            if actual_order != expected_order:
                _fail(loc, "paper-rank.v1 정렬/동점 규칙과 period_rank가 불일치")
        active_docs.append(doc)
    return tuple(active_docs)

def load_paper_content(content_root: Path) -> PaperContentCatalog:
    """원본 전체를 로드하고 교차 파일 불변식까지 검증한다. 파일이 없으면 빈 catalog."""
    papers_root = content_root / "papers"
    if not papers_root.exists():
        return PaperContentCatalog((), ())

    weekly_paths = sorted(
        path
        for path in papers_root.glob("[0-9][0-9][0-9][0-9]/*.json")
        if _ISSUE_RE.fullmatch(path.stem)
    )
    weekly = tuple(_read_model(path, PaperWeeklyContentDoc) for path in weekly_paths)
    ranking_pairs: list[tuple[Path, PaperRankingContentDoc]] = []
    for path in sorted((papers_root / "rankings").glob("*/*.json")):
        doc = _read_model(path, PaperRankingContentDoc)
        expected = (
            papers_root
            / "rankings"
            / doc.period
            / f"{doc.period_key}.v{doc.ranking_version}.json"
        )
        if path != expected:
            _fail(str(path), f"경로는 {expected}여야 함")
        ranking_pairs.append((path, doc))
    ranking_pairs.sort(key=lambda pair: str(pair[0]))
    ranking_paths = [path for path, _doc in ranking_pairs]
    rankings = tuple(doc for _path, doc in ranking_pairs)
    weekly_paths_by_key = {doc.issue_key: path for doc, path in zip(weekly, weekly_paths)}
    ranking_paths_by_key = {
        (doc.period, doc.period_key, doc.ranking_version): path
        for doc, path in zip(rankings, ranking_paths)
    }

    for doc, path in zip(weekly, weekly_paths):
        expected = papers_root / str(doc.range.start.year) / f"{doc.issue_key}.json"
        if path != expected:
            _fail(str(path), f"경로는 {expected}여야 함")
    papers = _validate_weekly(weekly, weekly_paths_by_key)
    active_rankings = _validate_rankings(rankings, papers, ranking_paths_by_key)
    return PaperContentCatalog(weekly, active_rankings)


def _paper_doc_signature(item) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "title_ko": item.title_ko,
        "authors": list(item.authors),
        "paper_published_at": item.paper_published_at,
        "identifiers": item.identifiers.model_dump(),
        "primary_publication": item.primary_publication.model_dump(),
        "alternate_links": sorted(
            (link.model_dump() for link in item.alternate_links), key=lambda link: link["url"]
        ),
        "abstract": item.abstract,
    }


def _paper_row_signature(paper: Paper) -> dict:
    identifiers = {"doi": None, "openalex_id": None, "arxiv_id": None}
    for identifier in paper.identifiers:
        key = f"{identifier.identifier_type}_id"
        if identifier.identifier_type == "doi":
            key = "doi"
        if key in identifiers:
            identifiers[key] = identifier.normalized_value
    primary = [publication for publication in paper.publications if publication.is_primary]
    publication = primary[0] if len(primary) == 1 else None
    primary_signature = None
    if publication is not None:
        primary_signature = {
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
    return {
        "id": paper.paper_key,
        "title": paper.title,
        "title_ko": paper.title_ko,
        "authors": list(paper.authors),
        "paper_published_at": paper.first_public_at,
        "identifiers": identifiers,
        "primary_publication": primary_signature,
        "alternate_links": sorted(
            (
                {
                    "kind": link.link_kind,
                    "label": link.label,
                    "url": link.url,
                    "access_status": link.access_status,
                    "license_code": link.license_code,
                    "license_url": link.license_url,
                    "license_checked_at": link.license_checked_at,
                }
                for link in paper.links
            ),
            key=lambda link: link["url"],
        ),
        "abstract": paper.abstract,
    }


def _weekly_doc_signature(doc: PaperWeeklyContentDoc) -> dict:
    return {
        "issue_key": doc.issue_key,
        "range": (doc.range.start, doc.range.end),
        "status": doc.status,
        "content_version": doc.content_version,
        "git_sha": doc.git_sha,
        "reviewed_at": doc.review.reviewed_at,
        "published_at": doc.review.published_at,
        "items": [
            {
                **_paper_doc_signature(item),
                "weekly_rank": item.weekly_rank,
                "weekly_rationale": item.weekly_rationale,
                "tldr": list(item.tldr),
                "related_lesson": item.related_lesson,
            }
            for item in sorted(doc.items, key=lambda value: value.weekly_rank)
        ],
    }


async def _locked_issue_rows(
    db: AsyncSession, issue: PaperIssue
) -> list[tuple[PaperIssueItem, Paper]]:
    return list(
        (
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
                .where(PaperIssueItem.issue_id == issue.id)
                .order_by(PaperIssueItem.weekly_rank)
                .with_for_update()
            )
        ).all()
    )


def _weekly_row_signature(
    issue: PaperIssue, rows: list[tuple[PaperIssueItem, Paper]]
) -> dict:
    return {
        "issue_key": issue.issue_key,
        "range": (issue.window_start, issue.window_end),
        "status": issue.status,
        "content_version": issue.content_version,
        "git_sha": issue.git_sha,
        "reviewed_at": issue.reviewed_at,
        "published_at": issue.published_at,
        "items": [
            {
                **_paper_row_signature(paper),
                "weekly_rank": item.weekly_rank,
                "weekly_rationale": item.weekly_rationale,
                "tldr": list(item.tldr_lines),
                "related_lesson": item.related_lesson,
            }
            for item, paper in rows
        ],
    }


def _require_transition(current: str, target: str, location: str) -> None:
    if target not in _ALLOWED_TRANSITIONS[current]:
        raise PaperContentError(f"{location}: 허용되지 않은 상태 전이 {current} -> {target}")


async def _matching_papers(db: AsyncSession, item) -> list[Paper]:
    identifiers = item.identifiers.model_dump()
    clauses = []
    for identifier_type, field_name in (
        ("doi", "doi"),
        ("openalex", "openalex_id"),
        ("arxiv", "arxiv_id"),
    ):
        value = identifiers[field_name]
        if value:
            clauses.append(
                (PaperIdentifier.identifier_type == identifier_type)
                & (PaperIdentifier.normalized_value == value)
            )
    matched_ids: set[UUID] = set()
    if clauses:
        matched_ids.update(
            (await db.scalars(select(PaperIdentifier.paper_id).where(or_(*clauses)))).all()
        )
    by_key = await db.scalar(select(Paper).where(Paper.paper_key == item.id).with_for_update())
    if by_key is not None:
        matched_ids.add(by_key.id)
    if not matched_ids:
        return []
    return list(
        (
            await db.scalars(
                select(Paper)
                .options(
                    selectinload(Paper.identifiers),
                    selectinload(Paper.publications).selectinload(
                        PaperPublication.doi_identifier
                    ),
                    selectinload(Paper.links),
                )
                .where(Paper.id.in_(matched_ids))
                .with_for_update()
            )
        ).all()
    )


def _ingestion_identity(item) -> tuple[str, str, str]:
    publication = item.primary_publication
    provider = publication.metadata_source
    if provider == "arxiv" and item.identifiers.arxiv_id:
        return provider, item.identifiers.arxiv_id, publication.landing_url
    if provider == "openalex" and item.identifiers.openalex_id:
        value = item.identifiers.openalex_id
        return provider, value, f"https://openalex.org/{value}"
    if provider == "crossref" and item.identifiers.doi:
        value = item.identifiers.doi
        return provider, value, f"https://api.crossref.org/works/{quote(value, safe='')}"
    external_id = item.identifiers.doi or item.identifiers.arxiv_id or item.id
    source_url = publication.review_evidence_url or publication.landing_url
    return provider, external_id, source_url


async def _upsert_ingestion(
    db: AsyncSession, paper: Paper, item
) -> PaperIngestionRecord:
    provider, external_id, source_url = _ingestion_identity(item)
    record = await db.scalar(
        select(PaperIngestionRecord)
        .where(
            PaperIngestionRecord.provider == provider,
            PaperIngestionRecord.external_id == external_id,
        )
        .with_for_update()
    )
    if record is None:
        record = PaperIngestionRecord(provider=provider, external_id=external_id)
        db.add(record)
    elif record.paper_id not in {None, paper.id}:
        raise PaperContentError(f"{item.id}: ingestion record가 다른 canonical paper와 충돌")
    publication = item.primary_publication
    record.source_url = source_url
    record.source_license_code = "CC0" if provider == "openalex" else None
    record.candidate_state = "matched"
    record.paper_id = paper.id
    record.metadata_snapshot = {
        "identifiers": item.identifiers.model_dump(),
        "title": item.title,
        "authors": list(item.authors),
        "venue": publication.venue,
        "publication_date": (
            publication.publication_date.isoformat()
            if publication.publication_date is not None
            else None
        ),
        "publication_type": publication.publication_type,
    }
    record.fetched_at = publication.metadata_checked_at
    record.identity_checked_at = publication.metadata_checked_at
    await db.flush()
    return record


async def _upsert_identifiers(
    db: AsyncSession, paper: Paper, item, ingestion: PaperIngestionRecord
) -> dict[str, PaperIdentifier]:
    rows: dict[str, PaperIdentifier] = {}
    values = item.identifiers.model_dump()
    for identifier_type, field_name in (
        ("doi", "doi"),
        ("openalex", "openalex_id"),
        ("arxiv", "arxiv_id"),
    ):
        value = values[field_name]
        if not value:
            continue
        identifier = await db.scalar(
            select(PaperIdentifier)
            .where(
                PaperIdentifier.identifier_type == identifier_type,
                PaperIdentifier.normalized_value == value,
            )
            .with_for_update()
        )
        if identifier is None:
            identifier = PaperIdentifier(
                paper_id=paper.id,
                identifier_type=identifier_type,
                normalized_value=value,
            )
            db.add(identifier)
        elif identifier.paper_id != paper.id:
            raise PaperContentError(f"{item.id}: {identifier_type}:{value} hard key 충돌")
        identifier.source_record_id = ingestion.id
        identifier.resolver_url = {
            "doi": f"https://doi.org/{value}",
            "openalex": f"https://openalex.org/{value}",
            "arxiv": f"https://arxiv.org/abs/{value}",
        }[identifier_type]
        identifier.verified_at = item.primary_publication.metadata_checked_at
        rows[identifier_type] = identifier
    await db.flush()
    return rows


async def _sync_publication_and_links(
    db: AsyncSession,
    paper: Paper,
    item,
    ingestion: PaperIngestionRecord,
    identifiers: dict[str, PaperIdentifier],
) -> None:
    primaries = list(
        (
            await db.scalars(
                select(PaperPublication)
                .where(PaperPublication.paper_id == paper.id, PaperPublication.is_primary.is_(True))
                .with_for_update()
            )
        ).all()
    )
    if len(primaries) > 1:
        raise PaperContentError(f"{item.id}: primary publication이 둘 이상입니다")
    row = primaries[0] if primaries else PaperPublication(paper_id=paper.id)
    if not primaries:
        db.add(row)
    doc = item.primary_publication
    row.source_record_id = ingestion.id
    row.publication_type = doc.publication_type
    row.review_status = doc.review_status
    row.venue_name = doc.venue
    row.publisher_name = doc.publisher
    row.publication_date = doc.publication_date
    row.doi_identifier_id = identifiers["doi"].id if "doi" in identifiers else None
    row.landing_url = doc.landing_url
    row.landing_url_kind = doc.landing_url_kind
    row.access_status = doc.access_status
    row.license_code = doc.license_code
    row.license_url = doc.license_url
    row.license_checked_at = doc.license_checked_at
    row.metadata_source = doc.metadata_source
    row.metadata_checked_at = doc.metadata_checked_at
    row.review_evidence_url = doc.review_evidence_url
    row.is_primary = True

    existing = list(
        (
            await db.scalars(
                select(PaperLink).where(PaperLink.paper_id == paper.id).with_for_update()
            )
        ).all()
    )
    target_urls = {link.url for link in item.alternate_links}
    for stale in existing:
        if stale.url not in target_urls:
            await db.delete(stale)
    by_url = {link.url: link for link in existing}
    for link_doc in item.alternate_links:
        link = by_url.get(link_doc.url)
        if link is None:
            link = PaperLink(paper_id=paper.id, url=link_doc.url)
            db.add(link)
        link.source_record_id = ingestion.id
        link.link_kind = link_doc.kind
        link.label = link_doc.label
        link.access_status = link_doc.access_status
        link.license_code = link_doc.license_code
        link.license_url = link_doc.license_url
        link.license_checked_at = link_doc.license_checked_at
    await db.flush()


async def _upsert_paper_v2(db: AsyncSession, item) -> Paper:
    matches = await _matching_papers(db, item)
    if len({row.id for row in matches}) > 1:
        raise PaperContentError(
            f"{item.id}: DOI/OpenAlex/arXiv hard identifier가 서로 다른 canonical paper와 충돌"
        )
    paper = matches[0] if matches else Paper()
    if not matches:
        db.add(paper)
    elif _paper_row_signature(paper) != _paper_doc_signature(item):
        published_owner = await db.scalar(
            select(PaperIssue.id)
            .join(PaperIssueItem, PaperIssueItem.issue_id == PaperIssue.id)
            .where(
                PaperIssueItem.paper_id == paper.id,
                PaperIssue.status == "published",
                PaperIssue.deleted_at.is_(None),
            )
            .limit(1)
        )
        if published_owner is not None:
            raise PaperContentError(
                f"{item.id}: published 주간 스냅샷의 canonical metadata는 변경할 수 없음"
            )

    publication = item.primary_publication
    paper.paper_key = item.id
    if item.identifiers.arxiv_id:
        paper.source_provider, paper.external_id = "arxiv", item.identifiers.arxiv_id
    elif item.identifiers.openalex_id:
        paper.source_provider, paper.external_id = "openalex", item.identifiers.openalex_id
    elif item.identifiers.doi:
        paper.source_provider, paper.external_id = "crossref", item.identifiers.doi
    else:
        paper.source_provider, paper.external_id = "other", item.id
    paper.doi = item.identifiers.doi
    paper.title = item.title
    paper.title_ko = item.title_ko
    paper.authors = item.authors
    paper.abstract = item.abstract
    paper.canonical_url = publication.landing_url
    paper.license_code = publication.license_code or "unknown"
    paper.license_url = publication.license_url
    paper.license_checked_at = publication.license_checked_at
    paper.venue = publication.venue
    paper.published_at = item.paper_published_at
    paper.first_public_at = item.paper_published_at
    paper.identity_status = "active"
    paper.merged_into_id = None
    await db.flush()

    ingestion = await _upsert_ingestion(db, paper, item)
    identifier_rows = await _upsert_identifiers(db, paper, item, ingestion)
    await _sync_publication_and_links(db, paper, item, ingestion, identifier_rows)
    return paper


async def _upsert_paper(db: AsyncSession, item) -> Paper:
    """Upsert one canonical work using exact hard identifiers only."""
    return await _upsert_paper_v2(db, item)


def _ranking_doc_signature(doc: PaperRankingContentDoc) -> dict:
    return {
        "period": doc.period,
        "range": (doc.range.start, doc.range.end),
        "ranking_as_of": doc.ranking_as_of,
        "content_version": doc.ranking_version,
        "status": doc.status,
        "published_at": doc.review.published_at if doc.status == "published" else None,
        "items": [
            {
                "paper_id": entry.paper_id,
                "period_rank": entry.period_rank,
                "citation_count": entry.ranking_basis.citation_count,
                "metrics_source": entry.ranking_basis.metrics_source,
                "citation_checked_at": entry.ranking_basis.citation_checked_at,
                "venue_tier": entry.ranking_basis.venue_tier,
                "venue_score": float(entry.ranking_basis.venue_score),
                "influence_score": float(entry.ranking_basis.influence_score),
                "editorial_score": float(entry.ranking_basis.editorial_score),
                "total_score": float(entry.ranking_basis.total_score),
                "policy_version": entry.ranking_basis.policy_version,
                "rationale": entry.ranking_basis.rationale,
            }
            for entry in sorted(doc.items, key=lambda value: value.period_rank)
        ],
    }


def _ranking_row_signature(rows: list[tuple[PaperPeriodRanking, PaperIssueItem, Paper]]) -> dict:
    first = rows[0][0]
    headers = {
        (
            ranking.period_type,
            ranking.period_start,
            ranking.period_end,
            ranking.ranking_as_of,
            ranking.content_version,
            ranking.status,
            ranking.published_at if ranking.status == "published" else None,
        )
        for ranking, _, _ in rows
    }
    if len(headers) != 1:
        raise PaperContentError(
            f"{first.period_type}:{first.period_start}:v{first.content_version}: "
            "기존 ranking group metadata/status가 일관되지 않음"
        )
    return {
        "period": first.period_type,
        "range": (first.period_start, first.period_end),
        "ranking_as_of": first.ranking_as_of,
        "content_version": first.content_version,
        "status": first.status,
        "published_at": first.published_at if first.status == "published" else None,
        "items": [
            {
                "paper_id": paper.paper_key,
                "period_rank": ranking.rank_position,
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
            }
            for ranking, _, paper in sorted(rows, key=lambda value: value[0].rank_position)
        ],
    }


async def _locked_period_rows(
    db: AsyncSession, period: str, period_start: date
) -> list[tuple[PaperPeriodRanking, PaperIssueItem, Paper]]:
    lock_key = f"paper-ranking:{period}:{period_start.isoformat()}"
    await db.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:lock_key))"), {"lock_key": lock_key}
    )
    return list(
        (
            await db.execute(
                select(PaperPeriodRanking, PaperIssueItem, Paper)
                .join(PaperIssueItem, PaperIssueItem.id == PaperPeriodRanking.paper_issue_item_id)
                .join(Paper, Paper.id == PaperIssueItem.paper_id)
                .where(
                    PaperPeriodRanking.period_type == period,
                    PaperPeriodRanking.period_start == period_start,
                )
                .order_by(
                    PaperPeriodRanking.content_version, PaperPeriodRanking.rank_position
                )
                .with_for_update()
            )
        ).all()
    )


async def _insert_ranking_group(
    db: AsyncSession,
    doc: PaperRankingContentDoc,
    actor_id: UUID,
    issue_items_by_paper_key: dict[str, PaperIssueItem],
) -> None:
    for entry in sorted(doc.items, key=lambda item: item.period_rank):
        issue_item = issue_items_by_paper_key.get(entry.paper_id)
        if issue_item is None:
            issue_item = await db.scalar(
                select(PaperIssueItem)
                .join(Paper, Paper.id == PaperIssueItem.paper_id)
                .where(Paper.paper_key == entry.paper_id)
            )
        if issue_item is None:
            raise PaperContentError(f"{doc.period_key}: 주간 선정에 없는 {entry.paper_id}")
        basis = entry.ranking_basis
        db.add(
            PaperPeriodRanking(
                period_type=doc.period,
                period_start=doc.range.start,
                period_end=doc.range.end,
                ranking_as_of=doc.ranking_as_of,
                content_version=doc.ranking_version,
                status=doc.status,
                paper_issue_item_id=issue_item.id,
                rank_position=entry.period_rank,
                citation_count=basis.citation_count,
                metrics_source=basis.metrics_source,
                citation_checked_at=basis.citation_checked_at,
                venue_tier=basis.venue_tier,
                venue_score=basis.venue_score,
                influence_score=basis.influence_score,
                editorial_score=basis.editorial_score,
                total_score=basis.total_score,
                ranking_policy_version=basis.policy_version,
                rationale=basis.rationale,
                ranked_by=actor_id,
                reviewed_by=actor_id if doc.status in {"approved", "published"} else None,
                published_at=doc.review.published_at if doc.status == "published" else None,
            )
        )


async def import_paper_content(
    db: AsyncSession,
    catalog: PaperContentCatalog,
    actor_id: UUID,
    *,
    cache_invalidator: PaperCacheInvalidator,
) -> PaperImportResult:
    """검증 완료 catalog를 잠금·상태전이 가드 아래 멱등 업서트한다.

    commit은 호출자 소유다. published 변경 시 필수 hook을 호출해 `/papers` 캐시를
    보수적으로 선무효화한다. 이후 DB rollback이 일어나도 cache miss만 생기므로 stale 노출은 없다.
    """
    mutated = False
    published_changed = False
    issue_items_by_paper_key: dict[str, PaperIssueItem] = {}
    for doc in catalog.weekly:
        match = _ISSUE_RE.fullmatch(doc.issue_key)
        assert match is not None
        issue = await db.scalar(
            select(PaperIssue)
            .where(PaperIssue.issue_key == doc.issue_key)
            .with_for_update()
        )
        if issue is None:
            issue = PaperIssue(issue_key=doc.issue_key, created_by=actor_id)
            db.add(issue)
            existing_rows: list[tuple[PaperIssueItem, Paper]] = []
        else:
            existing_rows = await _locked_issue_rows(db, issue)
            current_signature = _weekly_row_signature(issue, existing_rows)
            target_signature = _weekly_doc_signature(doc)
            if current_signature == target_signature:
                issue_items_by_paper_key.update(
                    {paper.paper_key: item for item, paper in existing_rows}
                )
                continue
            if issue.status == "published":
                raise PaperContentError(
                    f"{doc.issue_key}: published 주간 스냅샷은 동일 payload 재import만 허용"
                )
            _require_transition(issue.status, doc.status, doc.issue_key)
            if doc.content_version < issue.content_version:
                raise PaperContentError(
                    f"{doc.issue_key}: content_version 후퇴 "
                    f"{issue.content_version} -> {doc.content_version} 금지"
                )
            published_rank = await db.scalar(
                select(PaperPeriodRanking.id)
                .join(
                    PaperIssueItem,
                    PaperIssueItem.id == PaperPeriodRanking.paper_issue_item_id,
                )
                .where(
                    PaperIssueItem.issue_id == issue.id,
                    PaperPeriodRanking.status == "published",
                )
                .limit(1)
            )
            if published_rank is not None:
                raise PaperContentError(
                    f"{doc.issue_key}: published 기간순위가 참조하는 issue items 변경 금지"
                )
            await db.execute(delete(PaperIssueItem).where(PaperIssueItem.issue_id == issue.id))
            await db.flush()
        issue.iso_year = int(match.group("year"))
        issue.iso_week = int(match.group("week"))
        issue.window_start = doc.range.start
        issue.window_end = doc.range.end
        issue.status = doc.status
        issue.content_version = doc.content_version
        issue.git_sha = doc.git_sha
        issue.reviewed_by = actor_id if doc.status in {"approved", "published"} else None
        issue.published_by = actor_id if doc.status == "published" else None
        issue.reviewed_at = doc.review.reviewed_at
        issue.published_at = doc.review.published_at
        await db.flush()
        mutated = True
        if doc.status == "published":
            published_changed = True

        for item_doc in sorted(doc.items, key=lambda item: item.weekly_rank):
            paper = await _upsert_paper(db, item_doc)
            issue_item = PaperIssueItem(
                issue_id=issue.id,
                paper_id=paper.id,
                weekly_rank=item_doc.weekly_rank,
                weekly_rationale=item_doc.weekly_rationale,
                tldr_lines=item_doc.tldr,
                related_lesson=item_doc.related_lesson,
            )
            db.add(issue_item)
            await db.flush()
            issue_items_by_paper_key[item_doc.id] = issue_item

    ordered_rankings = sorted(
        catalog.rankings,
        key=lambda doc: (doc.period, doc.range.start, doc.ranking_version),
    )
    for doc in ordered_rankings:
        all_rows = await _locked_period_rows(db, doc.period, doc.range.start)
        by_version: dict[
            int, list[tuple[PaperPeriodRanking, PaperIssueItem, Paper]]
        ] = {}
        for row in all_rows:
            by_version.setdefault(row[0].content_version, []).append(row)
        existing = by_version.get(doc.ranking_version)
        max_version = max(by_version, default=0)
        target_signature = _ranking_doc_signature(doc)
        if existing:
            current_signature = _ranking_row_signature(existing)
            if current_signature == target_signature:
                continue
            current_status = existing[0][0].status
            if current_status == "published":
                raise PaperContentError(
                    f"{doc.period_key}.v{doc.ranking_version}: published ranking은 "
                    "동일 payload 재import만 허용; 새 version을 생성해야 함"
                )
            if doc.ranking_version < max_version:
                raise PaperContentError(
                    f"{doc.period_key}.v{doc.ranking_version}: 후속 version 존재 시 과거 draft 변경 금지"
                )
            _require_transition(current_status, doc.status, f"{doc.period_key}.v{doc.ranking_version}")
            await db.execute(
                delete(PaperPeriodRanking).where(
                    PaperPeriodRanking.period_type == doc.period,
                    PaperPeriodRanking.period_start == doc.range.start,
                    PaperPeriodRanking.content_version == doc.ranking_version,
                )
            )
            await db.flush()
        else:
            expected_version = max_version + 1
            # 과거 파일이 감사용 archive로만 남고 현재 주간 정본과 호환되지 않는
            # 경우, 빈 DB에는 최신 active version부터 시드할 수 있어야 한다.
            if max_version > 0 and doc.ranking_version != expected_version:
                raise PaperContentError(
                    f"{doc.period_key}: 새 ranking_version은 {expected_version}이어야 함, "
                    f"got {doc.ranking_version}"
                )
        await _insert_ranking_group(db, doc, actor_id, issue_items_by_paper_key)
        await db.flush()
        mutated = True
        if doc.status == "published":
            published_changed = True
    await db.flush()
    invalidated: frozenset[str] = frozenset()
    if published_changed:
        await cache_invalidator()
        invalidated = frozenset({PAPERS_CACHE_TAG})
    return PaperImportResult(mutated, published_changed, invalidated)
