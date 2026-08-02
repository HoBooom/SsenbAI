#!/usr/bin/env python3
"""Collect non-public source basis for Paper TL;DR authoring.

The generated basis files are editorial evidence only. They must not be exposed
through the learner API or copied verbatim into TL;DR text. Use them to author
short original Korean summaries grounded in abstract / introduction / conclusion
material from official metadata, repositories, or publisher text-mining links.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "_workspace" / "content" / "papers"
DEFAULT_OUTPUT = DEFAULT_CONTENT / "source-basis"
USER_AGENT = "SsenbAI paper content basis collector (mailto:dev@ssenb.ai)"
COMMERCIAL_LICENSE_CODES = frozenset({"cc-by", "cc-by-sa", "cc0", "public-domain"})


def clean_text(value: str) -> str:
    text = html.unescape(value or "")
    text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def abstract_from_inverted_index(index: dict[str, list[int]] | None) -> str:
    if not index:
        return ""
    max_index = max((position for positions in index.values() for position in positions), default=-1)
    if max_index < 0:
        return ""
    words = [""] * (max_index + 1)
    for word, positions in index.items():
        for position in positions:
            if 0 <= position <= max_index:
                words[position] = word
    return clean_text(" ".join(words))


def sentence_window(text: str, limit: int = 1800) -> str:
    text = clean_text(text)
    if len(text) <= limit:
        return text
    sentences = re.split(r"(?<=[.!?])\s+", text)
    output: list[str] = []
    length = 0
    for sentence in sentences:
        if length + len(sentence) > limit and output:
            break
        output.append(sentence)
        length += len(sentence) + 1
    return " ".join(output)[:limit].strip()


def extract_html_sections(markup: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    patterns = {
        "abstract": [
            r"(?is)<meta[^>]+name=[\"'](?:description|dc\.description|citation_abstract)[\"'][^>]+content=[\"']([^\"']+)",
            r"(?is)<h[12][^>]*>\s*Abstract\s*</h[12]>(.{0,9000}?)(?:<h[12]|Keywords|Introduction|1\.)",
            r"(?is)<section[^>]+class=[\"'][^\"']*abstract[^\"']*[\"'][^>]*>(.{0,9000}?)</section>",
            r"(?is)\bABSTRACT\b(.{0,7000}?)(?:\bKeywords\b|\bINTRODUCTION\b|\bArticle History\b)",
        ],
        "introduction": [
            r"(?is)<h[12][^>]*>\s*(?:1\.?\s*)?Introduction\s*</h[12]>(.{0,12000}?)(?:<h[12])",
            r"(?is)\bINTRODUCTION\b(.{0,9000}?)(?:\bMATERIALS|\bMETHODS|\bLITERATURE|\b2\.)",
        ],
        "conclusion": [
            r"(?is)<h[12][^>]*>\s*(?:\d+\.?\s*)?(?:Conclusion|Conclusions)\s*</h[12]>(.{0,12000}?)(?:<h[12]|References)",
            r"(?is)\bCONCLUSION\b(.{0,9000}?)(?:\bSIGNIFICANCE|\bREFERENCES\b)",
        ],
    }
    for section, section_patterns in patterns.items():
        for pattern in section_patterns:
            match = re.search(pattern, markup)
            if match:
                text = sentence_window(match.group(1))
                if len(text) > 80:
                    sections[section] = text
                    break
    return sections


def pdf_first_pages_text(content: bytes, *, first_page: int = 1, last_page: int = 3) -> str:
    with tempfile.TemporaryDirectory(prefix="ssenbai-paper-pdf-") as tmp:
        pdf = Path(tmp) / "paper.pdf"
        out = Path(tmp) / "paper.txt"
        pdf.write_bytes(content)
        subprocess.run(
            ["pdftotext", "-layout", "-f", str(first_page), "-l", str(last_page), str(pdf), str(out)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if not out.exists():
            return ""
        return sentence_window(out.read_text(encoding="utf-8", errors="ignore"), limit=2500)


@dataclass
class SourceHit:
    source: str
    url: str
    text: str

    def as_dict(self) -> dict[str, str]:
        return {"source": self.source, "url": self.url, "text": self.text}


class BasisCollector:
    def __init__(self) -> None:
        self.client = httpx.Client(
            timeout=40,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        )

    def close(self) -> None:
        self.client.close()

    def get(self, url: str, **kwargs: Any) -> httpx.Response | None:
        try:
            response = self.client.get(url, **kwargs)
            if response.status_code < 400:
                return response
        except httpx.HTTPError:
            return None
        return None

    def collect(self, item: dict[str, Any]) -> dict[str, Any]:
        identifiers = item.get("identifiers", {})
        title = item.get("title", "")
        hits: list[SourceHit] = []
        urls_seen: set[str] = set()

        openalex_id = identifiers.get("openalex_id")
        if openalex_id:
            response = self.get(
                f"https://api.openalex.org/works/{openalex_id}",
                params={"mailto": "dev@ssenb.ai"},
            )
            if response is not None:
                data = response.json()
                abstract = abstract_from_inverted_index(data.get("abstract_inverted_index"))
                if abstract:
                    hits.append(
                        SourceHit(
                            "openalex_abstract",
                            f"https://openalex.org/{openalex_id}",
                            sentence_window(abstract),
                        )
                    )

        licensed_links: list[dict[str, str]] = []
        publication = item.get("primary_publication") or {}
        for link in [
            {
                "kind": "primary",
                "url": publication.get("landing_url"),
                "license_code": publication.get("license_code"),
                "license_url": publication.get("license_url"),
            },
            *(item.get("alternate_links") or []),
        ]:
            code = str(link.get("license_code") or "").lower()
            url = str(link.get("url") or "")
            if code in COMMERCIAL_LICENSE_CODES and url.startswith("https://"):
                licensed_links.append(
                    {
                        "kind": str(link.get("kind") or "other"),
                        "url": url,
                        "license_code": code,
                        "license_url": str(link.get("license_url") or ""),
                    }
                )

        arxiv_id = identifiers.get("arxiv_id")
        licensed_arxiv = next(
            (link for link in licensed_links if "arxiv.org" in link["url"]),
            None,
        )
        if arxiv_id and licensed_arxiv:
            response = self.get("https://export.arxiv.org/api/query", params={"id_list": arxiv_id})
            if response is not None:
                match = re.search(r"<summary>(.*?)</summary>", response.text, re.S)
                if match:
                    hits.append(
                        SourceHit(
                            "arxiv_summary",
                            f"https://arxiv.org/abs/{arxiv_id}",
                            sentence_window(match.group(1)),
                        )
                    )

        doi = identifiers.get("doi")
        if doi and licensed_links:
            response = self.get(f"https://api.crossref.org/works/{quote(doi, safe='')}")
            if response is not None:
                abstract = clean_text(
                    (response.json().get("message") or {}).get("abstract") or ""
                )
                if abstract:
                    hits.append(
                        SourceHit(
                            "crossref_abstract_licensed",
                            f"https://api.crossref.org/works/{quote(doi, safe='')}",
                            sentence_window(abstract, limit=3200),
                        )
                    )

        candidate_urls = [
            (link["kind"], link["url"])
            for link in licensed_links
            if "arxiv.org" not in link["url"]
        ]

        for content_type, url in candidate_urls:
            if url in urls_seen:
                continue
            urls_seen.add(url)
            response = self.get(url)
            if response is None:
                continue
            header_type = response.headers.get("content-type", "")
            if "pdf" in header_type:
                text = pdf_first_pages_text(response.content)
                if text:
                    hits.append(SourceHit("pdf_first_pages", url, text))
                continue
            if "html" in header_type or content_type in {"text/html", "landing", "unspecified"}:
                sections = extract_html_sections(response.text)
                for section, text in sections.items():
                    hits.append(SourceHit(f"html_{section}", url, text))

        return {
            "paper_id": item.get("id"),
            "title": title,
            "basis_collected_at": "2026-08-02",
            "minimum_basis_policy": (
                "commercial-compatible licensed source required; abstract required; "
                "introduction/conclusion when accessible"
            ),
            "rights_evidence": licensed_links,
            "hits": [hit.as_dict() for hit in hits],
        }


def selected_weekly_paths(content: Path, issue_key: str | None) -> list[Path]:
    paths = sorted(
        path
        for year_dir in content.glob("[0-9][0-9][0-9][0-9]")
        if year_dir.is_dir()
        for path in year_dir.glob("[0-9][0-9][0-9][0-9]-W[0-9][0-9].json")
    )
    if issue_key:
        paths = [path for path in paths if path.stem == issue_key]
    return paths


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--issue-key")
    args = parser.parse_args()

    collector = BasisCollector()
    try:
        for weekly_path in selected_weekly_paths(args.content, args.issue_key):
            doc = json.loads(weekly_path.read_text(encoding="utf-8"))
            basis = {
                "schema_version": "paper-source-basis.v1",
                "issue_key": doc["issue_key"],
                "range": doc["range"],
                "items": [collector.collect(item) for item in doc["items"]],
            }
            out = args.output / weekly_path.parent.name / f"{weekly_path.stem}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(basis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            with_basis = sum(1 for item in basis["items"] if item["hits"])
            print(f"{doc['issue_key']}: source basis {with_basis}/{len(basis['items'])} -> {out}")
    finally:
        collector.close()


if __name__ == "__main__":
    main()
