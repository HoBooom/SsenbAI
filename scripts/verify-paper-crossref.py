#!/usr/bin/env python3
"""Verify selected journal/conference identities against Crossref metadata."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.domains.papers.identity import normalize_doi, normalize_title  # noqa: E402


async def verify_one(
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    item: dict[str, Any],
) -> dict[str, Any]:
    doi = normalize_doi((item.get("identifiers") or {}).get("doi"))
    if not doi:
        return {
            "paper_id": item["id"],
            "status": "not_applicable_preprint",
            "verified": item["primary_publication"]["review_status"] == "preprint",
        }
    error = ""
    async with semaphore:
        for attempt in range(4):
            try:
                response = await client.get(
                    f"https://api.crossref.org/works/{quote(doi, safe='')}"
                )
                response.raise_for_status()
                message = response.json().get("message") or {}
                titles = message.get("title") or []
                title_match = bool(titles) and normalize_title(titles[0]) == normalize_title(item["title"])
                expected_type = {
                    "journal": "journal-article",
                    "conference": "proceedings-article",
                }.get(item["primary_publication"]["publication_type"])
                crossref_type = message.get("type")
                venue = (message.get("container-title") or [None])[0]
                venue_lower = str(venue or "").lower()
                conference_series = (
                    crossref_type == "journal-article"
                    and "conference" in venue_lower
                    and "national academy" not in venue_lower
                )
                type_match = crossref_type == expected_type or (
                    expected_type == "proceedings-article" and conference_series
                )
                doi_match = normalize_doi(message.get("DOI")) == doi
                return {
                    "paper_id": item["id"],
                    "doi": doi,
                    "status": "verified" if title_match and type_match and doi_match else "mismatch",
                    "verified": title_match and type_match and doi_match,
                    "title_match": title_match,
                    "type_match": type_match,
                    "doi_match": doi_match,
                    "crossref_type": crossref_type,
                    "venue": venue,
                    "publisher": message.get("publisher"),
                }
            except (httpx.HTTPError, ValueError) as exc:
                error = f"{type(exc).__name__}: {str(exc)[:300]}"
                if attempt < 3:
                    await asyncio.sleep(float(2 ** attempt))
        return {
            "paper_id": item["id"],
            "doi": doi,
            "status": "source_error",
            "verified": False,
            "error": error,
        }


async def run(content: Path) -> dict[str, Any]:
    items = [
        item
        for path in sorted((content / "2026").glob("2026-W[0-9][0-9].json"))
        for item in (json.loads(path.read_text(encoding="utf-8")).get("items") or [])
    ]
    headers = {"User-Agent": "SsenbAI-Paper-Curation/1.0 (mailto:dev@ssenb.ai)"}
    semaphore = asyncio.Semaphore(5)
    async with httpx.AsyncClient(headers=headers, timeout=30) as client:
        results = await asyncio.gather(
            *(verify_one(client, semaphore, item) for item in items)
        )
    failed = [item for item in results if not item["verified"]]
    return {
        "schema_version": "paper-crossref-verification.v1",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "papers": len(results),
            "crossref_verified": sum(item["status"] == "verified" for item in results),
            "preprints_not_applicable": sum(
                item["status"] == "not_applicable_preprint" for item in results
            ),
            "failures": len(failed),
            "passed": len(failed) == 0,
        },
        "items": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--content", type=Path, default=ROOT / "_workspace" / "content" / "papers"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = asyncio.run(run(args.content))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    if not report["summary"]["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
