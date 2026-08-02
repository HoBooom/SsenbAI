"""OpenAlex(CC0) Paper 후보·인용지표 편집 도구.

이 스크립트는 콘텐츠 수집/편집 시에만 수동 실행한다. FastAPI 공개 `/papers` read path는
이 모듈을 import하거나 외부 API를 호출하지 않는다.

예:
  cd backend
  .venv/bin/python scripts/papers_openalex.py candidates \
    --from-date 2026-01-01 --to-date 2026-01-04 --output /tmp/candidates.json
  .venv/bin/python scripts/papers_openalex.py metrics \
    --content-root ../_workspace/content --output /tmp/paper-metrics.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, AsyncIterator
from urllib.parse import quote

import httpx

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.domains.papers.content import load_paper_content  # noqa: E402
from app.domains.papers.identity import (  # noqa: E402
    hard_keys,
    is_https_landing,
    is_metadata_url,
    normalize_arxiv_id,
    normalize_author,
    normalize_doi,
    normalize_openalex_id,
    normalize_title,
)

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
CROSSREF_WORKS_URL = "https://api.crossref.org/works"
ARXIV_SOURCE_ID = "S4306400194"
AI_SUBFIELDS = ("1702", "1707")  # Artificial Intelligence, Computer Vision and Pattern Recognition
_ARXIV_URL_RE = re.compile(
    r"https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/(?P<id>\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?"
)

COMMERCIAL_LICENSE_URLS = {
    "cc-by": "https://creativecommons.org/licenses/by/4.0/",
    "cc-by-sa": "https://creativecommons.org/licenses/by-sa/4.0/",
    "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "public-domain": "https://creativecommons.org/publicdomain/mark/1.0/",
}
COMMERCIAL_LICENSE_CODES = frozenset(COMMERCIAL_LICENSE_URLS)


def normalize_commercial_license(
    code: Any = None, url: Any = None
) -> tuple[str | None, str | None]:
    """Return only explicit licences that allow commercial reuse.

    Unknown, custom, non-commercial (NC), and no-derivatives (ND) terms are
    intentionally rejected for the conservative MVP publication gate.
    """
    raw_code = str(code or "").strip().lower().replace("_", "-")
    aliases = {
        "cc-by-4.0": "cc-by",
        "cc-by-3.0": "cc-by",
        "cc-by-sa-4.0": "cc-by-sa",
        "cc-by-sa-3.0": "cc-by-sa",
        "cc-zero": "cc0",
        "cc-0": "cc0",
        "pd": "public-domain",
    }
    normalized_code = aliases.get(raw_code, raw_code)
    if normalized_code in COMMERCIAL_LICENSE_CODES:
        return normalized_code, str(url or COMMERCIAL_LICENSE_URLS[normalized_code])

    raw_url = str(url or "").strip().lower()
    if not raw_url or "creativecommons.org/" not in raw_url:
        return None, None
    if "/licenses/by-nc" in raw_url or "-nc" in raw_url or "-nd" in raw_url:
        return None, None
    if "/licenses/by-sa/" in raw_url:
        return "cc-by-sa", str(url)
    if "/licenses/by/" in raw_url:
        return "cc-by", str(url)
    if "/publicdomain/zero/" in raw_url:
        return "cc0", str(url)
    if "/publicdomain/mark/" in raw_url:
        return "public-domain", str(url)
    return None, None


def _licensed_openalex_location(
    work: dict[str, Any],
) -> tuple[dict[str, Any], str | None, str | None]:
    """Choose the best OpenAlex location with an explicit commercial licence."""
    locations: list[dict[str, Any]] = []
    for location in (
        work.get("best_oa_location"),
        work.get("primary_location"),
        *(work.get("locations") or []),
    ):
        if isinstance(location, dict) and location not in locations:
            locations.append(location)
    for location in locations:
        code, license_url = normalize_commercial_license(location.get("license"))
        landing_url = location.get("landing_page_url")
        if code and isinstance(landing_url, str) and landing_url.startswith("https://"):
            return location, code, license_url
    return {}, None, None


def _crossref_commercial_license(
    message: dict[str, Any],
) -> tuple[str | None, str | None]:
    """Choose an explicit Crossref licence URL; dates alone never imply rights."""
    for license_item in message.get("license") or []:
        if not isinstance(license_item, dict):
            continue
        code, license_url = normalize_commercial_license(url=license_item.get("URL"))
        if code:
            return code, license_url
    return None, None


def build_candidate_filter(
    from_date: date, to_date: date, *, arxiv_only: bool = False
) -> str:
    if from_date < date(2026, 1, 1) or to_date < from_date:
        raise ValueError("후보 기간은 2026-01-01 이후의 올바른 범위여야 합니다")
    filters = [
        f"primary_topic.subfield.id:{'|'.join(AI_SUBFIELDS)}",
        f"from_publication_date:{from_date.isoformat()}",
        f"to_publication_date:{to_date.isoformat()}",
    ]
    if arxiv_only:
        filters.insert(0, f"primary_location.source.id:{ARXIV_SOURCE_ID}")
    return ",".join(filters)


def _arxiv_id(work: dict[str, Any]) -> str | None:
    values: list[str] = []
    values.extend(str(value) for value in (work.get("ids") or {}).values() if value)
    for location in work.get("locations") or []:
        values.extend(
            str(value)
            for value in (location.get("landing_page_url"), location.get("pdf_url"))
            if value
        )
    for value in values:
        match = _ARXIV_URL_RE.search(value)
        if match:
            return match.group("id")
    return None


def normalize_work(work: dict[str, Any]) -> dict[str, Any]:
    """OpenAlex 응답을 검토 가능한 최소 CC0 메타데이터로 축소한다."""
    arxiv_id = _arxiv_id(work)
    openalex_id = normalize_openalex_id(str(work.get("id") or ""))
    paper_key = f"arxiv:{arxiv_id}" if arxiv_id else f"openalex:{openalex_id}"
    primary_location = work.get("primary_location") or {}
    licensed_location, license_code, license_url = _licensed_openalex_location(work)
    canonical_url = (
        f"https://arxiv.org/abs/{arxiv_id}"
        if arxiv_id
        else (work.get("doi") or primary_location.get("landing_page_url"))
    )
    source = primary_location.get("source") or {}
    primary_topic = work.get("primary_topic") or {}
    source_type = str(source.get("type") or "").lower()
    crossref_type = str(work.get("type_crossref") or "").lower()
    work_type = str(work.get("type") or "").lower()
    publisher_doi = normalize_doi(work.get("doi"))
    if publisher_doi and crossref_type == "proceedings-article":
        publication_type, review_status = "conference", "unknown"
    elif publisher_doi and crossref_type == "journal-article":
        publication_type, review_status = "journal", "unknown"
    elif arxiv_id and (source.get("id") or "").rstrip("/").endswith(ARXIV_SOURCE_ID):
        publication_type, review_status = "preprint", "preprint"
    elif "conference" in source_type:
        publication_type, review_status = "conference", "unknown"
    elif source_type == "journal":
        publication_type, review_status = "journal", "unknown"
    elif work_type == "preprint" or arxiv_id:
        publication_type, review_status = "preprint", "preprint"
    else:
        publication_type, review_status = "other", "unknown"
    return {
        "provider": "openalex",
        "paper_id": paper_key,
        "identifiers": {
            "doi": normalize_doi(work.get("doi")),
            "openalex_id": openalex_id,
            "arxiv_id": normalize_arxiv_id(arxiv_id),
        },
        "openalex_id": openalex_id,
        "title": work.get("display_name") or work.get("title") or "",
        "authors": [
            authorship.get("author", {}).get("display_name", "")
            for authorship in work.get("authorships") or []
            if authorship.get("author", {}).get("display_name")
        ],
        "paper_published_at": work.get("publication_date"),
        "canonical_url": canonical_url,
        "doi": normalize_doi(work.get("doi")),
        "venue": source.get("display_name"),
        "publication_type": publication_type,
        "review_status": review_status,
        "license_code": license_code,
        "license_url": license_url,
        "licensed_source_url": (
            licensed_location.get("landing_page_url")
        ),
        "has_abstract": bool(work.get("abstract_inverted_index")),
        "citation_count": int(work.get("cited_by_count") or 0),
        "primary_topic": {
            "id": primary_topic.get("id"),
            "display_name": primary_topic.get("display_name"),
            "subfield": (primary_topic.get("subfield") or {}).get("id"),
        },
    }


async def iter_candidate_works(
    client: httpx.AsyncClient,
    from_date: date,
    to_date: date,
    *,
    mailto: str = "",
    api_key: str = "",
    max_pages: int | None = None,
    arxiv_only: bool = False,
) -> AsyncIterator[dict[str, Any]]:
    cursor = "*"
    page = 0
    while cursor and (max_pages is None or page < max_pages):
        params = {
            "filter": build_candidate_filter(from_date, to_date, arxiv_only=arxiv_only),
            "per-page": "200",
            "cursor": cursor,
        }
        if mailto:
            params["mailto"] = mailto
        if api_key:
            params["api_key"] = api_key
        response = await _get_with_retry(
            client, OPENALEX_WORKS_URL, params=params, attempts=4
        )
        payload = response.json()
        for work in payload.get("results") or []:
            yield work
        next_cursor = (payload.get("meta") or {}).get("next_cursor")
        cursor = next_cursor if next_cursor and next_cursor != cursor else ""
        page += 1


async def collect_candidates(
    from_date: date,
    to_date: date,
    *,
    mailto: str = "",
    api_key: str = "",
    max_pages: int | None = None,
    arxiv_only: bool = False,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    headers = {"User-Agent": "SsenbAI-Paper-Curation/1.0"}
    async with httpx.AsyncClient(
        headers=headers, timeout=httpx.Timeout(30.0), transport=transport
    ) as client:
        items = [
            normalize_work(work)
            async for work in iter_candidate_works(
                client,
                from_date,
                to_date,
                mailto=mailto,
                api_key=api_key,
                max_pages=max_pages,
                arxiv_only=arxiv_only,
            )
        ]
    items = [
        item
        for item in items
        if item["publication_type"] in {"journal", "conference", "preprint"}
    ]
    # OpenAlex 중복 location 결과가 생겨도 paper_id 기준 하나만 남기고 영향 신호 순으로 정렬한다.
    deduped = {item["paper_id"]: item for item in items if item["paper_id"]}
    ordered = sorted(
        deduped.values(), key=lambda item: (-item["citation_count"], item["paper_id"])
    )
    return {
        "schema_version": "openalex-paper-candidates.v1",
        "source": "openalex",
        "source_license": "CC0",
        "filter": build_candidate_filter(from_date, to_date, arxiv_only=arxiv_only),
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "items": ordered,
    }


def _crossref_date(message: dict[str, Any]) -> str | None:
    for field in ("published-print", "published-online", "published", "created"):
        date_parts = ((message.get(field) or {}).get("date-parts") or [])
        if not date_parts or not date_parts[0]:
            continue
        parts = list(date_parts[0]) + [1, 1]
        try:
            return date(int(parts[0]), int(parts[1]), int(parts[2])).isoformat()
        except (TypeError, ValueError):
            continue
    return None


def normalize_crossref_work(message: dict[str, Any]) -> dict[str, Any]:
    """Keep reusable bibliographic facts only; never copy abstract/link/full text."""
    doi = normalize_doi(message.get("DOI"))
    crossref_type = message.get("type")
    publication_type = "journal" if crossref_type == "journal-article" else "conference"
    titles = message.get("title") or []
    authors = [
        " ".join(part for part in (author.get("given"), author.get("family")) if part)
        for author in message.get("author") or []
    ]
    license_code, license_url = _crossref_commercial_license(message)
    return {
        "provider": "crossref",
        "paper_id": f"doi:{doi}" if doi else "",
        "identifiers": {"doi": doi, "openalex_id": None, "arxiv_id": None},
        "title": titles[0] if titles else "",
        "authors": [author for author in authors if author],
        "paper_published_at": _crossref_date(message),
        "canonical_url": f"https://doi.org/{doi}" if doi else None,
        "doi": doi,
        "venue": (message.get("container-title") or [None])[0],
        "publisher": message.get("publisher"),
        "publication_type": publication_type,
        "review_status": "unknown",
        "license_code": license_code,
        "license_url": license_url,
        "licensed_source_url": next(
            (
                link.get("URL")
                for link in message.get("link") or []
                if isinstance(link, dict)
                and isinstance(link.get("URL"), str)
                and link["URL"].startswith("https://")
            ),
            None,
        ),
        "citation_count": int(message.get("is-referenced-by-count") or 0),
    }


async def collect_crossref_candidates(
    from_date: date,
    to_date: date,
    *,
    mailto: str = "",
    max_pages: int | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    if from_date < date(2026, 1, 1) or to_date < from_date:
        raise ValueError("후보 기간은 2026-01-01 이후의 올바른 범위여야 합니다")
    headers = {"User-Agent": "SsenbAI-Paper-Curation/1.0"}
    items: list[dict[str, Any]] = []
    async with httpx.AsyncClient(
        headers=headers, timeout=httpx.Timeout(30.0), transport=transport
    ) as client:
        for work_type in ("journal-article", "proceedings-article"):
            cursor = "*"
            page = 0
            while cursor and (max_pages is None or page < max_pages):
                params = {
                    "filter": (
                        f"from-pub-date:{from_date.isoformat()},"
                        f"until-pub-date:{to_date.isoformat()},type:{work_type}"
                    ),
                    "query.bibliographic": "artificial intelligence computer vision",
                    "rows": "200",
                    "cursor": cursor,
                }
                if mailto:
                    params["mailto"] = mailto
                response = await _get_with_retry(
                    client, CROSSREF_WORKS_URL, params=params, attempts=4
                )
                message = response.json().get("message") or {}
                items.extend(
                    normalize_crossref_work(work)
                    for work in message.get("items") or []
                    if work.get("type") == work_type
                )
                next_cursor = message.get("next-cursor")
                cursor = next_cursor if next_cursor and next_cursor != cursor else ""
                page += 1
    deduped = {item["paper_id"]: item for item in items if item["paper_id"]}
    return {
        "schema_version": "crossref-paper-candidates.v1",
        "source": "crossref",
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "items": sorted(
            deduped.values(), key=lambda item: (-item["citation_count"], item["paper_id"])
        ),
    }


def dedupe_candidates(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Transitive exact hard-key dedupe; title/author similarity never merges."""
    groups: list[dict[str, Any]] = []
    for item in items:
        keys = set(hard_keys(item.get("identifiers") or {}))
        overlaps = [group for group in groups if keys & group["_keys"]]
        if not overlaps:
            groups.append({**item, "_keys": keys, "observed_by": [item["provider"]]})
            continue
        survivor = overlaps[0]
        survivor["_keys"].update(keys)
        survivor["observed_by"] = sorted(set(survivor["observed_by"] + [item["provider"]]))
        survivor_identifiers = survivor.setdefault("identifiers", {})
        for key, value in (item.get("identifiers") or {}).items():
            if value and not survivor_identifiers.get(key):
                survivor_identifiers[key] = value
        if not survivor.get("doi") and item.get("doi"):
            survivor["doi"] = item["doi"]
        if not survivor.get("license_code") and item.get("license_code"):
            survivor["license_code"] = item["license_code"]
            survivor["license_url"] = item.get("license_url")
            survivor["licensed_source_url"] = item.get("licensed_source_url")
        for field in ("venue", "publisher"):
            if not survivor.get(field) and item.get(field):
                survivor[field] = item[field]
        for extra in overlaps[1:]:
            survivor["_keys"].update(extra["_keys"])
            survivor["observed_by"] = sorted(
                set(survivor["observed_by"] + extra["observed_by"])
            )
            groups.remove(extra)
    for group in groups:
        group.pop("_keys", None)
    return sorted(groups, key=lambda item: item["paper_id"])


async def collect_source_neutral_candidates(
    from_date: date,
    to_date: date,
    *,
    mailto: str = "",
    api_key: str = "",
    max_pages: int | None = None,
    arxiv_only: bool = False,
) -> dict[str, Any]:
    openalex = await collect_candidates(
        from_date,
        to_date,
        mailto=mailto,
        api_key=api_key,
        max_pages=max_pages,
        arxiv_only=arxiv_only,
    )
    if arxiv_only:
        combined = openalex["items"]
        crossref_items: list[dict[str, Any]] = []
    else:
        crossref = await collect_crossref_candidates(
            from_date, to_date, mailto=mailto, max_pages=max_pages
        )
        crossref_items = crossref["items"]
        combined = dedupe_candidates(openalex["items"] + crossref_items)
    return {
        "schema_version": "paper-candidates.v2",
        "sources": ["openalex"] if arxiv_only else ["openalex", "crossref"],
        "arxiv_only": arxiv_only,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "items": combined,
        "counts": {
            "openalex": len(openalex["items"]),
            "crossref": len(crossref_items),
            "deduped": len(combined),
        },
    }


async def collect_weekly_batched_candidates(
    from_date: date,
    to_date: date,
    *,
    mailto: str = "",
    api_key: str = "",
    max_pages: int | None = 1,
    concurrency: int = 4,
    openalex_only: bool = False,
) -> dict[str, Any]:
    """Collect each calendar week independently so all months get equal coverage."""
    if not 1 <= concurrency <= 8:
        raise ValueError("weekly batch concurrency는 1..8이어야 합니다")
    ranges: list[tuple[date, date]] = []
    cursor = from_date
    while cursor <= to_date:
        week_end = min(cursor + timedelta(days=6 - cursor.weekday()), to_date)
        ranges.append((cursor, week_end))
        cursor = week_end + timedelta(days=1)

    semaphore = asyncio.Semaphore(concurrency)

    async def collect_range(start: date, end: date) -> dict[str, Any]:
        async with semaphore:
            if openalex_only:
                return await collect_candidates(
                    start,
                    end,
                    mailto=mailto,
                    api_key=api_key,
                    max_pages=max_pages,
                )
            return await collect_source_neutral_candidates(
                start,
                end,
                mailto=mailto,
                api_key=api_key,
                max_pages=max_pages,
            )

    docs = await asyncio.gather(
        *(collect_range(start, end) for start, end in ranges)
    )
    combined = dedupe_candidates(
        [item for doc in docs for item in doc.get("items") or []]
    )
    return {
        "schema_version": "paper-candidates.v3",
        "sources": ["openalex"] if openalex_only else ["openalex", "crossref"],
        "collection_strategy": "weekly_batches",
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "items": combined,
        "counts": {
            "ranges": len(ranges),
            "raw": sum(len(doc.get("items") or []) for doc in docs),
            "deduped": len(combined),
            "commercial_licensed": sum(
                item.get("license_code") in COMMERCIAL_LICENSE_CODES
                for item in combined
            ),
        },
        "ranges": [
            {
                "from_date": start.isoformat(),
                "to_date": end.isoformat(),
                "candidates": len(doc.get("items") or []),
                "commercial_licensed": sum(
                    item.get("license_code") in COMMERCIAL_LICENSE_CODES
                    for item in doc.get("items") or []
                ),
            }
            for (start, end), doc in zip(ranges, docs, strict=True)
        ],
    }


def exact_match_proposal(
    content_item: dict[str, Any], candidates: list[dict[str, Any]]
) -> dict[str, Any] | None:
    """Return a review proposal; never mutate identity or review status."""
    title = normalize_title(content_item["title"])
    arxiv_id = normalize_arxiv_id(content_item["identifiers"].get("arxiv_id"))
    authors = {normalize_author(author) for author in content_item.get("authors") or []}
    hard_matches: list[dict[str, Any]] = []
    title_author_matches: list[dict[str, Any]] = []
    for candidate in candidates:
        candidate_arxiv = normalize_arxiv_id(
            (candidate.get("identifiers") or {}).get("arxiv_id")
        )
        hard_match = arxiv_id is not None and candidate_arxiv == arxiv_id
        if hard_match:
            hard_matches.append(candidate)
            continue
        if normalize_title(candidate.get("title") or "") != title:
            continue
        candidate_authors = {
            normalize_author(author) for author in candidate.get("authors") or []
        }
        author_match = bool(authors & candidate_authors)
        if author_match:
            title_author_matches.append(candidate)
    if len(hard_matches) == 1:
        return {**hard_matches[0], "match_kind": "hard_arxiv_id"}
    if hard_matches or len(title_author_matches) != 1:
        return None
    return {**title_author_matches[0], "match_kind": "title_author"}


def peer_reviewed_promotion(
    content_item: dict[str, Any],
    crossref_message: dict[str, Any],
    *,
    official_landing_url: str,
    checked_at: str,
) -> dict[str, Any] | None:
    """Build a promotion only after exact Crossref verification and official landing proof."""
    doi = normalize_doi(crossref_message.get("DOI"))
    if not doi or crossref_message.get("type") not in {
        "journal-article",
        "proceedings-article",
    }:
        return None
    if not is_https_landing(official_landing_url) or is_metadata_url(official_landing_url):
        return None
    host = (httpx.URL(official_landing_url).host or "").lower()
    if host in {"doi.org", "dx.doi.org", "arxiv.org", "www.arxiv.org"}:
        return None
    titles = crossref_message.get("title") or []
    if not titles or normalize_title(titles[0]) != normalize_title(content_item["title"]):
        return None
    content_authors = {normalize_author(value) for value in content_item.get("authors") or []}
    crossref_authors = {
        normalize_author(
            " ".join(part for part in (author.get("given"), author.get("family")) if part)
        )
        for author in crossref_message.get("author") or []
    }
    if not content_authors & crossref_authors:
        return None
    publication_type = (
        "journal" if crossref_message["type"] == "journal-article" else "conference"
    )
    identifiers = dict(content_item["identifiers"])
    identifiers["doi"] = doi
    primary = {
        "publication_type": publication_type,
        "review_status": "peer_reviewed",
        "venue": (crossref_message.get("container-title") or [None])[0],
        "publisher": crossref_message.get("publisher"),
        "publication_date": _crossref_date(crossref_message),
        "doi": doi,
        "landing_url": official_landing_url,
        "landing_url_kind": "official",
        "access_status": "unknown",
        "license_code": None,
        "license_url": None,
        "license_checked_at": None,
        "metadata_source": "crossref",
        "metadata_checked_at": checked_at,
        "review_evidence_url": official_landing_url,
    }
    alternates = list(content_item.get("alternate_links") or [])
    arxiv_id = identifiers.get("arxiv_id")
    if arxiv_id:
        arxiv_url = f"https://arxiv.org/abs/{arxiv_id}"
        if not any(link.get("url") == arxiv_url for link in alternates):
            alternates.append(
                {
                    "kind": "arxiv",
                    "label": "arXiv 무료 원문",
                    "url": arxiv_url,
                    "access_status": "free",
                    "license_code": None,
                    "license_url": None,
                    "license_checked_at": None,
                }
            )
    return {
        "identifiers": identifiers,
        "primary_publication": primary,
        "alternate_links": alternates,
    }


def openalex_search_query(title: str) -> str:
    """Build a Lucene-safe OpenAlex `search` value.

    OpenAlex interprets ``?`` and ``*`` as wildcards and rejects them outside
    exact-search mode. The canonical title normalizer removes all query syntax.
    """
    query = " ".join(normalize_title(title).split())[:240].strip()
    if not query:
        raise ValueError("OpenAlex 검색에 사용할 안전한 제목 토큰이 없습니다")
    return query


def openalex_exact_batch_query(titles: list[str]) -> str:
    """Build one quoted OR query for OpenAlex ``search.exact`` (<4 KiB)."""
    query = " OR ".join(f'"{openalex_search_query(title)}"' for title in titles)
    if len(query.encode("utf-8")) >= 4000:
        raise ValueError("OpenAlex search.exact batch query는 4KB 미만이어야 합니다")
    return query


def source_error_detail(
    provider: str, stage: str, exc: Exception
) -> dict[str, Any]:
    status_code = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
    retryable = (
        isinstance(exc, httpx.RequestError)
        or status_code == 429
        or (status_code is not None and status_code >= 500)
    )
    return {
        "provider": provider,
        "stage": stage,
        "error_type": type(exc).__name__,
        "http_status": status_code,
        "retryable": retryable,
        "message": str(exc)[:500],
    }


def source_error_report(
    paper_id: str,
    provider: str,
    stage: str,
    exc: Exception,
    *,
    query: str | None = None,
) -> dict[str, Any]:
    report: dict[str, Any] = {
        "paper_id": paper_id,
        "status": "source_error",
        "errors": [source_error_detail(provider, stage, exc)],
    }
    if query is not None:
        report["query"] = query
    return report


async def _get_with_retry(
    client: httpx.AsyncClient,
    url: str,
    *,
    params: dict[str, str] | None = None,
    attempts: int = 2,
) -> httpx.Response:
    """Retry one transient source failure, while leaving permanent 4xx isolated."""
    for attempt in range(attempts):
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response
        except httpx.HTTPStatusError as exc:
            transient = exc.response.status_code == 429 or exc.response.status_code >= 500
            if not transient or attempt == attempts - 1:
                raise
            retry_after = exc.response.headers.get("Retry-After")
            try:
                delay = min(15.0, max(1.0, float(retry_after or 2 ** attempt)))
            except ValueError:
                delay = float(2 ** attempt)
            await asyncio.sleep(delay)
        except httpx.RequestError:
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(float(2 ** attempt))
    raise RuntimeError("unreachable")


async def _enrich_matched_item(
    client: httpx.AsyncClient,
    item: dict[str, Any],
    candidates: list[dict[str, Any]],
    *,
    apply: bool,
) -> tuple[dict[str, Any] | None, bool, bool, bool]:
    """Return report, content-mutated, OpenAlex-linked, review-promoted."""
    proposal = exact_match_proposal(item, candidates)
    if proposal is None:
        return None, False, False, False
    doi = normalize_doi((proposal.get("identifiers") or {}).get("doi"))
    openalex_id = normalize_openalex_id(
        (proposal.get("identifiers") or {}).get("openalex_id")
    )
    report: dict[str, Any] = {
        "paper_id": item["id"],
        "match": proposal["match_kind"],
        "openalex_id": openalex_id,
        "doi": doi,
        "status": "proposal_only",
    }
    if proposal["match_kind"] == "title_author":
        return report, False, False, False

    current_openalex_id = normalize_openalex_id(item["identifiers"].get("openalex_id"))
    if openalex_id is None:
        report["errors"] = [
            {
                "provider": "openalex",
                "stage": "hard_id_link",
                "error_type": "MissingIdentifier",
                "http_status": None,
                "retryable": False,
                "message": "hard arXiv match에 OpenAlex Work ID가 없습니다",
            }
        ]
        return report, False, False, False
    if current_openalex_id not in {None, openalex_id}:
        report["errors"] = [
            {
                "provider": "openalex",
                "stage": "hard_id_link",
                "error_type": "IdentityConflict",
                "http_status": None,
                "retryable": False,
                "message": f"기존 {current_openalex_id}와 후보 {openalex_id}가 충돌합니다",
            }
        ]
        return report, False, False, False

    mutated = False
    report["openalex_link"] = (
        "already_linked" if current_openalex_id == openalex_id else "ready"
    )
    if apply and current_openalex_id != openalex_id:
        item["identifiers"]["openalex_id"] = openalex_id
        report["openalex_link"] = "applied"
        mutated = True
    if not doi:
        return report, mutated, True, False

    try:
        crossref = await _get_with_retry(
            client, f"{CROSSREF_WORKS_URL}/{quote(doi, safe='')}"
        )
        payload = crossref.json()
        if not isinstance(payload, dict):
            raise ValueError("Crossref 응답 최상위 값이 object가 아닙니다")
        message = payload.get("message") or {}
    except (httpx.HTTPError, ValueError) as exc:
        report["errors"] = [source_error_detail("crossref", "doi_verification", exc)]
        return report, mutated, True, False
    try:
        resolver = await _get_with_retry(
            client, f"https://doi.org/{quote(doi, safe='/')}"
        )
    except httpx.HTTPError as exc:
        report["errors"] = [source_error_detail("doi", "landing_resolution", exc)]
        return report, mutated, True, False
    promotion = peer_reviewed_promotion(
        item,
        message,
        official_landing_url=str(resolver.url),
        checked_at=datetime.now(timezone.utc).isoformat(),
    )
    if promotion is None:
        return report, mutated, True, False
    report["status"] = "verified_peer_reviewed"
    report["official_landing_url"] = str(resolver.url)
    if apply:
        item.update(promotion)
        mutated = True
        return report, mutated, True, True
    return report, mutated, True, False


async def enrich_content(
    content_root: Path,
    *,
    mailto: str = "",
    api_key: str = "",
    apply: bool = False,
    limit: int | None = None,
    batch_size: int = 3,
    only_missing_openalex: bool = False,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    if not 1 <= batch_size <= 3:
        raise ValueError("OpenAlex search.exact long-phrase 제한 때문에 batch_size는 1..3이어야 합니다")
    paths = sorted((content_root / "papers").glob("[0-9][0-9][0-9][0-9]/*.json"))
    proposals: list[dict[str, Any]] = []
    checked = 0
    promoted = 0
    linked_openalex = 0
    openalex_search_batches = 0
    skipped = 0
    headers = {"User-Agent": "SsenbAI-Paper-Curation/1.0"}
    async with httpx.AsyncClient(
        headers=headers,
        timeout=httpx.Timeout(30.0),
        follow_redirects=True,
        transport=transport,
    ) as client:
        for path in paths:
            doc = json.loads(path.read_text(encoding="utf-8"))
            dirty = False
            doc_items = list(doc.get("items") or [])
            if only_missing_openalex:
                missing_items = []
                for item in doc_items:
                    if normalize_openalex_id(item["identifiers"].get("openalex_id")):
                        skipped += 1
                    else:
                        missing_items.append(item)
                doc_items = missing_items
            if limit is not None:
                doc_items = doc_items[: max(0, limit - checked)]
            for offset in range(0, len(doc_items), batch_size):
                batch = doc_items[offset : offset + batch_size]
                checked += len(batch)
                batch_query = None
                try:
                    batch_query = openalex_exact_batch_query(
                        [item["title"] for item in batch]
                    )
                    params = {"search.exact": batch_query, "per-page": "100"}
                    if mailto:
                        params["mailto"] = mailto
                    if api_key:
                        params["api_key"] = api_key
                    openalex_search_batches += 1
                    response = await _get_with_retry(
                        client, OPENALEX_WORKS_URL, params=params
                    )
                    payload = response.json()
                    if not isinstance(payload, dict):
                        raise ValueError("OpenAlex 응답 최상위 값이 object가 아닙니다")
                    candidates = dedupe_candidates(
                        [
                            normalize_work(work)
                            for work in (payload.get("results") or [])[:100]
                        ]
                    )
                except (httpx.HTTPError, ValueError) as exc:
                    proposals.extend(
                        source_error_report(
                            item["id"],
                            "openalex",
                            "title_search_batch",
                            exc,
                            query=batch_query,
                        )
                        for item in batch
                    )
                    continue
                for item in batch:
                    report, item_dirty, linked, review_promoted = await _enrich_matched_item(
                        client,
                        item,
                        candidates,
                        apply=apply,
                    )
                    dirty = dirty or item_dirty
                    linked_openalex += int(linked)
                    promoted += int(review_promoted)
                    if report is not None:
                        proposals.append(report)
            if dirty:
                path.write_text(
                    json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
            if limit is not None and checked >= limit:
                break
    return {
        "schema_version": "paper-enrichment-proposals.v1",
        "checked": checked,
        "skipped": skipped,
        "proposals": sum(
            proposal["status"] != "source_error" for proposal in proposals
        ),
        "verified_peer_reviewed": sum(
            proposal["status"] == "verified_peer_reviewed" for proposal in proposals
        ),
        "linked_openalex": linked_openalex,
        "openalex_search_batches": openalex_search_batches,
        "openalex_auth": "api_key" if api_key else "anonymous",
        "errors": sum(
            proposal["status"] == "source_error" or bool(proposal.get("errors"))
            for proposal in proposals
        ),
        "applied": promoted,
        "warnings": (
            []
            if api_key
            else [
                "OPENALEX_API_KEY가 없습니다. 최대 3편 search.exact 배치로 요청 수를 줄였지만 "
                "무키 일일 search 100회 공유 한도 때문에 반복 실행·재시도는 중단될 수 있습니다."
            ]
        ),
        "items": proposals,
    }


async def refresh_metrics(
    content_root: Path,
    *,
    mailto: str = "",
    api_key: str = "",
    max_pages: int | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    catalog = load_paper_content(content_root)
    weekly_items = [item for issue in catalog.weekly for item in issue.items]
    if not weekly_items:
        raise ValueError("주간 Paper 콘텐츠가 없습니다")
    from_date = min(item.paper_published_at for item in weekly_items)
    to_date = max(item.paper_published_at for item in weekly_items)
    candidates = await collect_candidates(
        from_date,
        to_date,
        mailto=mailto,
        api_key=api_key,
        max_pages=max_pages,
        transport=transport,
    )
    by_id = {item["paper_id"]: item for item in candidates["items"]}
    checked_at = datetime.now(timezone.utc).isoformat()
    metrics = []
    missing = []
    for item in sorted(weekly_items, key=lambda value: value.id):
        candidate = by_id.get(item.id)
        if candidate is None:
            missing.append(item.id)
            continue
        metrics.append(
            {
                "paper_id": item.id,
                "openalex_id": candidate["openalex_id"],
                "citation_count": candidate["citation_count"],
                "metrics_source": "openalex",
                "citation_checked_at": checked_at,
            }
        )
    return {
        "schema_version": "paper-metrics.v1",
        "source": "openalex",
        "source_license": "CC0",
        "citation_checked_at": checked_at,
        "items": metrics,
        "missing_paper_ids": missing,
    }


def _write_json(doc: dict[str, Any], output: Path | None) -> None:
    rendered = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    if output is None:
        print(rendered, end="")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")


def migrate_content_v2(content_root: Path) -> dict[str, int]:
    """Mechanically project legacy weekly source metadata into truthful v2 preprints."""
    changed = 0
    items = 0
    for path in sorted((content_root / "papers").glob("[0-9][0-9][0-9][0-9]/*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        if raw.get("schema_version") == "paper-weekly.v2":
            items += len(raw.get("items") or [])
            continue
        if raw.get("schema_version") != "paper-weekly.v1":
            continue
        for item in raw["items"]:
            source = item.pop("source")
            venue = item.pop("venue", None)
            arxiv_id = source["external_id"] if source["provider"] == "arxiv" else None
            doi = normalize_doi(source.get("doi"))
            item["identifiers"] = {
                "doi": doi,
                "openalex_id": None,
                "arxiv_id": arxiv_id,
            }
            item["primary_publication"] = {
                "publication_type": "preprint",
                "review_status": "preprint",
                "venue": venue,
                "publisher": None,
                "publication_date": item["paper_published_at"],
                "doi": None,
                "landing_url": source["canonical_url"],
                "landing_url_kind": "arxiv",
                "access_status": "free",
                "license_code": (
                    None if source.get("license_code") == "unknown" else source.get("license_code")
                ),
                "license_url": source.get("license_url"),
                "license_checked_at": source.get("license_checked_at"),
                "metadata_source": "arxiv",
                "metadata_checked_at": source["license_checked_at"],
                "review_evidence_url": None,
            }
            item["alternate_links"] = []
            items += 1
        raw["schema_version"] = "paper-weekly.v2"
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        changed += 1
    return {"changed_files": changed, "items": items}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpenAlex Paper 편집용 수집기")
    sub = parser.add_subparsers(dest="command", required=True)
    candidates = sub.add_parser("candidates")
    candidates.add_argument("--from-date", type=date.fromisoformat, required=True)
    candidates.add_argument("--to-date", type=date.fromisoformat, required=True)
    candidates.add_argument("--output", type=Path)
    candidates.add_argument("--max-pages", type=int)
    candidates.add_argument("--arxiv-only", action="store_true")
    candidates.add_argument("--weekly-batches", action="store_true")
    candidates.add_argument("--openalex-only", action="store_true")
    candidates.add_argument("--concurrency", type=int, default=4)
    metrics = sub.add_parser("metrics")
    metrics.add_argument(
        "--content-root", type=Path, default=BACKEND_DIR.parent / "_workspace" / "content"
    )
    metrics.add_argument("--output", type=Path)
    metrics.add_argument("--max-pages", type=int)
    migrate = sub.add_parser("migrate-content-v2")
    migrate.add_argument(
        "--content-root", type=Path, default=BACKEND_DIR.parent / "_workspace" / "content"
    )
    enrich = sub.add_parser("enrich")
    enrich.add_argument(
        "--content-root", type=Path, default=BACKEND_DIR.parent / "_workspace" / "content"
    )
    enrich.add_argument("--output", type=Path)
    enrich.add_argument("--apply", action="store_true")
    enrich.add_argument("--limit", type=int)
    enrich.add_argument("--batch-size", type=int, default=3)
    enrich.add_argument("--only-missing-openalex", action="store_true")
    return parser


async def _main() -> None:
    args = _parser().parse_args()
    mailto = os.getenv("OPENALEX_MAILTO", "")
    api_key = os.getenv("OPENALEX_API_KEY", "")
    if args.command == "candidates":
        if args.weekly_batches:
            if args.arxiv_only:
                raise ValueError("--weekly-batches와 --arxiv-only는 함께 사용할 수 없습니다")
            doc = await collect_weekly_batched_candidates(
                args.from_date,
                args.to_date,
                mailto=mailto,
                api_key=api_key,
                max_pages=args.max_pages or 1,
                concurrency=args.concurrency,
                openalex_only=args.openalex_only,
            )
        else:
            doc = await collect_source_neutral_candidates(
                args.from_date,
                args.to_date,
                mailto=mailto,
                api_key=api_key,
                max_pages=args.max_pages,
                arxiv_only=args.arxiv_only,
            )
    elif args.command == "metrics":
        doc = await refresh_metrics(
            args.content_root,
            mailto=mailto,
            api_key=api_key,
            max_pages=args.max_pages,
        )
    elif args.command == "migrate-content-v2":
        print(json.dumps(migrate_content_v2(args.content_root), ensure_ascii=False))
        return
    else:
        doc = await enrich_content(
            args.content_root,
            mailto=mailto,
            api_key=api_key,
            apply=args.apply,
            limit=args.limit,
            batch_size=args.batch_size,
            only_missing_openalex=args.only_missing_openalex,
        )
    _write_json(doc, args.output)


if __name__ == "__main__":
    asyncio.run(_main())
