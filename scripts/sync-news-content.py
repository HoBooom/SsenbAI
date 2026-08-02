#!/usr/bin/env python3
"""Validate the canonical weekly news feed and sync its public frontend mirror.

The canonical document keeps per-line evidence URLs for internal provenance.
The generated frontend fixture intentionally omits those internal URLs and
contains only the public ``news.v2`` contract.

Usage:
    python3 scripts/sync-news-content.py
    python3 scripts/sync-news-content.py --check
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_workspace" / "content" / "news.json"
TARGET = ROOT / "frontend" / "src" / "content" / "news.json"

ALLOWED_TAGS = {
    "AI 기술",
    "AI 사회",
    "GitHub",
    "LLM",
    "에이전트",
    "멀티모달",
    "생성형 AI",
    "오픈소스",
    "연구",
    "산업",
    "정책·규제",
    "보안",
    "로보틱스",
    "인프라",
}
PUBLIC_FIELDS = (
    "id",
    "week_start",
    "rank",
    "tags",
    "title",
    "tldr",
    "source_name",
    "original_url",
    "source_published_at",
)


class NewsValidationError(ValueError):
    """Raised when the canonical news document fails an MVP gate."""


def _require_https(value: Any, field: str, item_id: str) -> str:
    if not isinstance(value, str):
        raise NewsValidationError(f"{item_id}: {field} must be a string")
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise NewsValidationError(f"{item_id}: {field} must be an absolute HTTPS URL")
    return value


def _parse_iso_date(value: Any, field: str, item_id: str) -> date:
    if not isinstance(value, str):
        raise NewsValidationError(f"{item_id}: {field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise NewsValidationError(f"{item_id}: invalid {field}: {value}") from exc


def validate_and_public_doc(doc: Any) -> dict[str, Any]:
    if not isinstance(doc, dict) or doc.get("schema_version") != "news.v2":
        raise NewsValidationError("schema_version must be news.v2")
    items = doc.get("items")
    if not isinstance(items, list) or not items:
        raise NewsValidationError("items must be a non-empty array")

    ids: set[str] = set()
    urls: set[str] = set()
    by_week: dict[date, list[dict[str, Any]]] = defaultdict(list)
    public_items: list[dict[str, Any]] = []

    for raw in items:
        if not isinstance(raw, dict):
            raise NewsValidationError("every item must be an object")
        item_id = raw.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            raise NewsValidationError("every item requires a non-empty id")
        if item_id in ids:
            raise NewsValidationError(f"duplicate id: {item_id}")
        ids.add(item_id)

        week_start = _parse_iso_date(raw.get("week_start"), "week_start", item_id)
        if week_start.weekday() != 0:
            raise NewsValidationError(f"{item_id}: week_start must be a Monday")
        published = _parse_iso_date(
            raw.get("source_published_at"), "source_published_at", item_id
        )
        if not week_start <= published <= week_start + timedelta(days=6):
            raise NewsValidationError(
                f"{item_id}: source_published_at must fall within its Monday-Sunday week"
            )

        rank = raw.get("rank")
        if not isinstance(rank, int) or isinstance(rank, bool) or not 1 <= rank <= 10:
            raise NewsValidationError(f"{item_id}: rank must be an integer from 1 to 10")

        tags = raw.get("tags")
        if not isinstance(tags, list) or not 1 <= len(tags) <= 4:
            raise NewsValidationError(f"{item_id}: tags must contain 1 to 4 values")
        if len(tags) != len(set(tags)):
            raise NewsValidationError(f"{item_id}: tags must not repeat")
        unknown_tags = set(tags) - ALLOWED_TAGS
        if unknown_tags:
            raise NewsValidationError(
                f"{item_id}: unsupported tags: {sorted(unknown_tags)}"
            )

        title = raw.get("title")
        source_name = raw.get("source_name")
        if not isinstance(title, str) or not title.strip():
            raise NewsValidationError(f"{item_id}: title is required")
        if not isinstance(source_name, str) or not source_name.strip():
            raise NewsValidationError(f"{item_id}: source_name is required")

        tldr = raw.get("tldr")
        if not isinstance(tldr, list) or not 3 <= len(tldr) <= 5:
            raise NewsValidationError(f"{item_id}: tldr must contain 3 to 5 lines")
        for line_no, line in enumerate(tldr, start=1):
            if not isinstance(line, str) or not line.strip():
                raise NewsValidationError(f"{item_id}: tldr line {line_no} is empty")
            if "\n" in line or "\r" in line:
                raise NewsValidationError(f"{item_id}: tldr line {line_no} contains a newline")
            if len(line) > 120:
                raise NewsValidationError(
                    f"{item_id}: tldr line {line_no} exceeds 120 characters"
                )

        original_url = _require_https(raw.get("original_url"), "original_url", item_id)
        if original_url in urls:
            raise NewsValidationError(f"duplicate original_url: {original_url}")
        urls.add(original_url)

        evidence_urls = raw.get("evidence_urls")
        if not isinstance(evidence_urls, list) or len(evidence_urls) != len(tldr):
            raise NewsValidationError(
                f"{item_id}: evidence_urls must map one HTTPS URL to each TL;DR line"
            )
        for line_no, evidence_url in enumerate(evidence_urls, start=1):
            _require_https(evidence_url, f"evidence_urls[{line_no}]", item_id)

        by_week[week_start].append(raw)
        public_items.append({field: raw[field] for field in PUBLIC_FIELDS})

    for week_start, week_items in sorted(by_week.items()):
        if len(week_items) != 10:
            raise NewsValidationError(
                f"{week_start.isoformat()}: expected exactly 10 items, got {len(week_items)}"
            )
        ranks = {item["rank"] for item in week_items}
        if ranks != set(range(1, 11)):
            raise NewsValidationError(
                f"{week_start.isoformat()}: ranks must be exactly 1..10"
            )
        tag_counts = Counter(tag for item in week_items for tag in item["tags"])
        required = {"AI 기술": 5, "AI 사회": 2, "GitHub": 2}
        missing = {
            tag: minimum - tag_counts[tag]
            for tag, minimum in required.items()
            if tag_counts[tag] < minimum
        }
        if missing:
            raise NewsValidationError(
                f"{week_start.isoformat()}: weekly tag coverage shortfall: {missing}"
            )

    public_items.sort(key=lambda item: (item["week_start"], -item["rank"]), reverse=True)
    return {"schema_version": "news.v2", "items": public_items}


def _serialized(doc: dict[str, Any]) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate and fail when the generated frontend mirror is stale",
    )
    args = parser.parse_args()

    if not SOURCE.is_file():
        raise SystemExit(f"canonical news document not found: {SOURCE}")
    source_doc = json.loads(SOURCE.read_text(encoding="utf-8"))
    public_doc = validate_and_public_doc(source_doc)
    output = _serialized(public_doc)

    if args.check:
        current = TARGET.read_text(encoding="utf-8") if TARGET.is_file() else None
        if current != output:
            raise SystemExit(
                "frontend news fixture is stale; run python3 scripts/sync-news-content.py"
            )
        print(f"news OK — {len(public_doc['items'])} items; frontend mirror is current")
        return

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(output, encoding="utf-8")
    print(f"synced news — {len(public_doc['items'])} items → {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
