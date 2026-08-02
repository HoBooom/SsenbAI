#!/usr/bin/env python3
"""Validate the conservative MVP commercial-use gate for the Paper corpus."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "_workspace" / "content" / "papers"
ALLOWED_LICENSES = frozenset({"cc-by", "cc-by-sa", "cc0", "public-domain"})
FORBIDDEN_TLDR_TERMS = (
    "openalex",
    "crossref",
    "doi 메타",
    "라이선스 확인",
    "수집 과정",
    "후보를 수집",
    "제공된 근거",
    "근거에는",
    "근거에 제시",
    "근거에서는",
    "정확한 수치는 근거",
    "제목과 제공된",
)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def licensed_link(item: dict[str, Any]) -> dict[str, Any] | None:
    publication = item.get("primary_publication") or {}
    links = [
        {"url": publication.get("landing_url"), **publication},
        *(item.get("alternate_links") or []),
    ]
    return next(
        (
            link
            for link in links
            if str(link.get("license_code") or "").lower() in ALLOWED_LICENSES
            and str(link.get("url") or "").startswith("https://")
        ),
        None,
    )


def audit(content: Path) -> dict[str, Any]:
    weekly_paths = sorted((content / "2026").glob("2026-W[0-9][0-9].json"))
    failures: list[dict[str, str]] = []
    selected: list[dict[str, Any]] = []
    ids: list[str] = []
    for weekly_path in weekly_paths:
        doc = read_json(weekly_path)
        issue_key = doc.get("issue_key") or weekly_path.stem
        items = doc.get("items") or []
        if len(items) != 5:
            failures.append({"paper_id": issue_key, "reason": f"weekly_count:{len(items)}"})
        if doc.get("status") != "in_review":
            failures.append({"paper_id": issue_key, "reason": "status_not_in_review"})
        basis_path = content / "source-basis" / "2026" / weekly_path.name
        basis_items = {
            item.get("paper_id"): item
            for item in (read_json(basis_path).get("items") or [])
        } if basis_path.is_file() else {}
        for item in items:
            paper_id = str(item.get("id") or "")
            ids.append(paper_id)
            rights = licensed_link(item)
            basis = basis_items.get(paper_id) or {}
            if rights is None:
                failures.append({"paper_id": paper_id, "reason": "no_compatible_license"})
            basis_hits = basis.get("hits") or []
            if not basis_hits:
                failures.append({"paper_id": paper_id, "reason": "no_source_basis"})
            elif max(len(str(hit.get("text") or "")) for hit in basis_hits) < 300:
                failures.append({"paper_id": paper_id, "reason": "source_basis_not_substantive"})
            evidence_codes = {
                str(evidence.get("license_code") or "").lower()
                for evidence in basis.get("rights_evidence") or []
            }
            if not evidence_codes & ALLOWED_LICENSES:
                failures.append({"paper_id": paper_id, "reason": "basis_rights_missing"})
            title_ko = str(item.get("title_ko") or "")
            if not title_ko or title_ko.endswith("의 한국어 해설"):
                failures.append({"paper_id": paper_id, "reason": "title_ko_not_translated"})
            tldr = item.get("tldr") or []
            if len(tldr) != 4 or any(len(str(line).strip()) < 45 for line in tldr):
                failures.append({"paper_id": paper_id, "reason": "tldr_depth"})
            normalized_tldr = " ".join(str(line).lower() for line in tldr)
            if any(term in normalized_tldr for term in FORBIDDEN_TLDR_TERMS):
                failures.append({"paper_id": paper_id, "reason": "tldr_collection_process"})
            selected.append(
                {
                    "issue_key": issue_key,
                    "paper_id": paper_id,
                    "license_code": rights.get("license_code") if rights else None,
                    "licensed_source_url": rights.get("url") if rights else None,
                    "source_basis_hits": len(basis_hits),
                }
            )

    if len(weekly_paths) != 31:
        failures.append({"paper_id": "corpus", "reason": f"weekly_files:{len(weekly_paths)}"})
    if len(ids) != 155:
        failures.append({"paper_id": "corpus", "reason": f"paper_count:{len(ids)}"})
    if len(set(ids)) != len(ids):
        failures.append({"paper_id": "corpus", "reason": "duplicate_paper_ids"})

    old_ranking = content / "rankings" / "year" / "2026.v2.json"
    new_ranking = content / "rankings" / "year" / "2026.v3.json"
    old_ids = {
        item["paper_id"] for item in (read_json(old_ranking).get("items") or [])
    } if old_ranking.is_file() else set()
    new_ids = {
        item["paper_id"] for item in (read_json(new_ranking).get("items") or [])
    } if new_ranking.is_file() else set(ids)
    return {
        "schema_version": "paper-commercial-use-audit.v1",
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "policy": {
            "allowed_licenses": sorted(ALLOWED_LICENSES),
            "requires_https_landing": True,
            "requires_actual_source_basis": True,
            "forbids_nc_nd_unknown": True,
            "content_status": "in_review_until_human_approval",
        },
        "summary": {
            "weekly_issues": len(weekly_paths),
            "papers": len(ids),
            "unique_papers": len(set(ids)),
            "retained_from_v2": len(old_ids & new_ids),
            "replaced_from_v2": len(new_ids - old_ids),
            "removed_from_v2": len(old_ids - new_ids),
            "passed": len(failures) == 0,
            "failure_count": len(failures),
        },
        "failures": failures,
        "selected": selected,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(args.content)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    if not report["summary"]["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
