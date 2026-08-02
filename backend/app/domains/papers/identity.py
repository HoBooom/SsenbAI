"""Canonical Paper hard-identifier normalization.

Only these exact keys may merge works automatically. Title/author normalization is
deliberately exposed for review proposals, never as a canonical merge key.
"""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import unquote, urlparse

_ARXIV_VERSION_RE = re.compile(r"v\d+$", re.IGNORECASE)
_NON_WORD_RE = re.compile(r"[^0-9a-z]+")


def normalize_doi(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = unquote(value.strip()).lower()
    normalized = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", normalized)
    normalized = re.sub(r"^doi:\s*", "", normalized).strip()
    if not normalized:
        return None
    # DataCite's arXiv resolver DOI is an alias of the arXiv identifier, not a
    # publisher DOI and never peer-review evidence.
    if normalized.startswith("10.48550/arxiv."):
        return None
    return normalized


def normalize_openalex_id(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().rstrip("/").rsplit("/", 1)[-1].upper()
    return normalized if re.fullmatch(r"W\d+", normalized) else None


def normalize_arxiv_id(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    normalized = re.sub(r"^https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/", "", normalized)
    normalized = re.sub(r"^arxiv:\s*", "", normalized)
    normalized = normalized.removesuffix(".pdf")
    normalized = _ARXIV_VERSION_RE.sub("", normalized)
    return normalized or None


def normalize_title(value: str) -> str:
    ascii_title = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return _NON_WORD_RE.sub(" ", ascii_title.lower()).strip()


def normalize_author(value: str) -> str:
    return normalize_title(value)


def is_https_landing(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        return False
    path = parsed.path.lower().rstrip("/")
    return not (path.endswith(".pdf") or "/pdf/" in f"{path}/")


def is_metadata_url(value: str) -> bool:
    host = (urlparse(value).hostname or "").lower()
    return host in {
        "api.openalex.org",
        "openalex.org",
        "api.crossref.org",
        "search.crossref.org",
    }


def hard_keys(identifiers: dict[str, str | None]) -> frozenset[tuple[str, str]]:
    keys: set[tuple[str, str]] = set()
    for kind, normalizer in (
        ("doi", normalize_doi),
        ("openalex", normalize_openalex_id),
        ("arxiv", normalize_arxiv_id),
    ):
        normalized = normalizer(identifiers.get(f"{kind}_id" if kind != "doi" else "doi"))
        if normalized:
            keys.add((kind, normalized))
    return frozenset(keys)
