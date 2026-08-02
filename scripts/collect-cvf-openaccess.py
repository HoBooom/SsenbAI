#!/usr/bin/env python3
"""Collect CVF open-access proceedings metadata for Paper curation."""

from __future__ import annotations

import argparse
import gzip
import html
import json
import re
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


BASE = "https://openaccess.thecvf.com"
DEFAULT_CONFERENCES = {
    "CVPR2026": {
        "url": f"{BASE}/CVPR2026?day=all",
        "venue": "IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)",
        "date": "2026-05-23",
        "tier": "A*",
    },
    "WACV2026": {
        "url": f"{BASE}/WACV2026?day=all",
        "venue": "IEEE/CVF Winter Conference on Applications of Computer Vision (WACV)",
        "date": "2026-02-24",
        "tier": "B",
    },
}


class CVFParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[dict[str, Any]] = []
        self._in_title = False
        self._title_href = ""
        self._title_parts: list[str] = []
        self._current: dict[str, Any] | None = None
        self._author_value: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "dt" and attr.get("class") == "ptitle":
            if self._current is not None:
                self.items.append(self._current)
            self._in_title = True
            self._title_href = ""
            self._title_parts = []
            self._current = {"authors": []}
        elif self._in_title and tag == "a":
            self._title_href = attr.get("href") or ""
        elif tag == "input" and attr.get("name") == "query_author":
            self._author_value = attr.get("value")

    def handle_endtag(self, tag: str) -> None:
        if tag == "dt" and self._in_title:
            title = html.unescape(" ".join(self._title_parts))
            title = re.sub(r"\s+", " ", title).strip()
            if self._current is not None:
                self._current["title"] = title
                self._current["landing_url"] = (
                    self._title_href if self._title_href.startswith("http") else f"{BASE}{self._title_href}"
                )
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)
        if self._author_value and self._current is not None:
            author = html.unescape(self._author_value).strip()
            if author and author not in self._current["authors"]:
                self._current["authors"].append(author)
            self._author_value = None

    def close(self) -> None:
        super().close()
        if self._current is not None and self._current.get("title"):
            self.items.append(self._current)
            self._current = None


def fetch(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SsenbAI-Paper-Curation/1.0",
            "Accept-Encoding": "gzip",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    return raw.decode("utf-8", errors="replace")


def collect() -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    for key, meta in DEFAULT_CONFERENCES.items():
        parser = CVFParser()
        parser.feed(fetch(meta["url"]))
        parser.close()
        for index, item in enumerate(parser.items, start=1):
            slug = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:140]
            items.append(
                {
                    "provider": "publisher",
                    "paper_id": f"cvf:{key.lower()}:{slug}",
                    "identifiers": {"doi": None, "openalex_id": None, "arxiv_id": None},
                    "openalex_id": None,
                    "title": item["title"],
                    "authors": item["authors"],
                    "paper_published_at": meta["date"],
                    "canonical_url": item["landing_url"],
                    "doi": None,
                    "venue": meta["venue"],
                    "publisher": "Computer Vision Foundation",
                    "publication_type": "conference",
                    "review_status": "peer_reviewed",
                    "license_code": "copyright retained by authors or other copyright holders",
                    "citation_count": max(0, 2000 - index) if key == "CVPR2026" else max(0, 800 - index),
                    "source_note": "CVF Open Access proceedings page; ranking citation_count is a deterministic venue-priority proxy until OpenAlex metrics are linked.",
                }
            )
    return {
        "schema_version": "cvf-paper-candidates.v1",
        "source": "cvf-openaccess",
        "source_license": "public metadata",
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    doc = collect()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"items": len(doc["items"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
