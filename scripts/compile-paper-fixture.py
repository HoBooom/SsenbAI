#!/usr/bin/env python3
"""Compile Paper content-as-code into the frontend mock API fixture.

The learner API only exposes ``published`` rows from PostgreSQL.  Local mock mode
also needs to preview ``in_review`` content before the mandatory human publish
gate, so this compiler creates the same ``paper-trends.v2`` wire documents from
the review source files without changing their lifecycle status.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "_workspace" / "content" / "papers"
DEFAULT_OUTPUT = ROOT / "frontend" / "src" / "content" / "papers.json"


class CompileError(ValueError):
    """Raised when content cannot satisfy the public Paper API contract."""


def load_json(path: Path) -> dict[str, Any]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CompileError(f"{path}: JSON을 읽을 수 없습니다: {exc}") from exc
    if not isinstance(document, dict):
        raise CompileError(f"{path}: 최상위 값은 object여야 합니다")
    return document


def as_api_item(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": item["id"],
        "title": item["title"],
        "title_ko": item["title_ko"],
        "authors": item["authors"],
        "paper_published_at": item["paper_published_at"],
        "identifiers": item["identifiers"],
        "primary_publication": item["primary_publication"],
        "alternate_links": item["alternate_links"],
        "issue_key": item["issue_key"],
        "weekly_rank": item["weekly_rank"],
        "weekly_rationale": item["weekly_rationale"],
        "period_rank": None,
        "ranking_basis": None,
        "tldr": item["tldr"],
        "related_lesson": item.get("related_lesson"),
    }


def compile_fixture(source: Path) -> dict[str, Any]:
    weekly_paths = sorted(
        path
        for year_dir in source.glob("[0-9][0-9][0-9][0-9]")
        if year_dir.is_dir() and int(year_dir.name) >= 2026
        for path in year_dir.glob("[0-9][0-9][0-9][0-9]-W[0-9][0-9].json")
    )
    if not weekly_paths:
        raise CompileError(f"{source}: 주간 Paper 문서가 없습니다")

    responses: list[dict[str, Any]] = []
    papers: dict[str, dict[str, Any]] = {}

    for path in weekly_paths:
        doc = load_json(path)
        if doc.get("schema_version") != "paper-weekly.v2":
            raise CompileError(f"{path}: schema_version이 paper-weekly.v2가 아닙니다")
        if doc.get("status") not in {"in_review", "approved", "published"}:
            continue
        items = doc.get("items")
        if not isinstance(items, list) or len(items) != 5:
            raise CompileError(f"{path}: 주간 이슈는 정확히 5편이어야 합니다")
        if [item.get("weekly_rank") for item in items] != [1, 2, 3, 4, 5]:
            raise CompileError(f"{path}: weekly_rank는 1..5 오름차순이어야 합니다")

        api_items: list[dict[str, Any]] = []
        for raw in items:
            paper_id = raw.get("id")
            if not isinstance(paper_id, str) or not paper_id:
                raise CompileError(f"{path}: paper id가 없습니다")
            if paper_id in papers:
                raise CompileError(f"{path}: 다른 주차와 paper id가 중복됩니다: {paper_id}")
            if not isinstance(raw.get("title_ko"), str) or not raw["title_ko"].strip():
                raise CompileError(f"{path}#{paper_id}: 한글 제목이 필요합니다")
            if not isinstance(raw.get("tldr"), list) or len(raw["tldr"]) != 4:
                raise CompileError(f"{path}#{paper_id}: TL;DR은 정확히 4단이어야 합니다")
            if not isinstance(raw.get("identifiers"), dict):
                raise CompileError(f"{path}#{paper_id}: identifiers가 필요합니다")
            if not isinstance(raw.get("primary_publication"), dict):
                raise CompileError(f"{path}#{paper_id}: primary_publication이 필요합니다")
            if not isinstance(raw.get("alternate_links"), list):
                raise CompileError(f"{path}#{paper_id}: alternate_links가 필요합니다")
            joined = {**raw, "issue_key": doc["issue_key"]}
            api_item = as_api_item(joined)
            papers[paper_id] = api_item
            api_items.append(api_item)

        updated_at = (
            doc["review"]["published_at"]
            if doc["status"] == "published"
            else max(
                item["primary_publication"]["metadata_checked_at"] for item in api_items
            )
        )
        if not updated_at:
            raise CompileError(f"{path}: published 문서에는 review.published_at이 필요합니다")
        responses.append(
            {
                "schema_version": "paper-trends.v2",
                "content_status": doc["status"],
                "period": "week",
                "period_key": doc["issue_key"],
                "range": doc["range"],
                "ranking_version": None,
                "ranking_as_of": None,
                "items": api_items,
                "total": 5,
                "page": 1,
                "page_size": 5,
                "updated_at": updated_at,
            }
        )

    ranking_candidates: dict[tuple[str, str], tuple[int, Path]] = {}
    for path in sorted((source / "rankings").glob("*/*.json")):
        doc = load_json(path)
        if doc.get("schema_version") != "paper-ranking.v1":
            raise CompileError(f"{path}: schema_version이 paper-ranking.v1이 아닙니다")
        period = doc.get("period")
        period_key = doc.get("period_key")
        version = doc.get("ranking_version")
        if period not in {"month", "year"} or not isinstance(period_key, str) or not isinstance(version, int):
            raise CompileError(f"{path}: period/period_key/ranking_version이 올바르지 않습니다")
        key = (period, period_key)
        previous = ranking_candidates.get(key)
        if previous is None or version > previous[0]:
            ranking_candidates[key] = (version, path)

    ranking_paths = [path for _, path in sorted(ranking_candidates.values(), key=lambda pair: str(pair[1]))]
    for path in ranking_paths:
        doc = load_json(path)
        if doc.get("status") not in {"in_review", "approved", "published"}:
            continue
        period = doc.get("period")
        if period not in {"month", "year"}:
            raise CompileError(f"{path}: period는 month 또는 year여야 합니다")
        ranked = sorted(doc.get("items", []), key=lambda entry: entry["period_rank"])
        if [entry["period_rank"] for entry in ranked] != list(range(1, len(ranked) + 1)):
            raise CompileError(f"{path}: period_rank가 1부터 연속적이지 않습니다")

        api_items: list[dict[str, Any]] = []
        for entry in ranked:
            paper_id = entry["paper_id"]
            if paper_id not in papers:
                raise CompileError(f"{path}: 주간 선정에 없는 paper id입니다: {paper_id}")
            api_items.append(
                {
                    **papers[paper_id],
                    "period_rank": entry["period_rank"],
                    "ranking_basis": entry["ranking_basis"],
                }
            )

        total = len(api_items)
        for offset in range(0, total, 20):
            page_items = api_items[offset : offset + 20]
            updated_at = (
                doc["review"]["published_at"]
                if doc["status"] == "published"
                else max(item["ranking_basis"]["citation_checked_at"] for item in page_items)
            )
            if not updated_at:
                raise CompileError(f"{path}: published 문서에는 review.published_at이 필요합니다")
            responses.append(
                {
                    "schema_version": "paper-trends.v2",
                    "content_status": doc["status"],
                    "period": period,
                    "period_key": doc["period_key"],
                    "range": doc["range"],
                    "ranking_version": doc["ranking_version"],
                    "ranking_as_of": doc["ranking_as_of"],
                    "items": page_items,
                    "total": total,
                    "page": offset // 20 + 1,
                    "page_size": 20,
                    "updated_at": updated_at,
                }
            )

    return {"schema_version": "paper-trends-fixture.v2", "responses": responses}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--check",
        action="store_true",
        help="출력 파일을 수정하지 않고 source와 동일한지 검사합니다",
    )
    args = parser.parse_args()

    fixture = compile_fixture(args.source)
    rendered = json.dumps(fixture, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text(encoding="utf-8") != rendered:
            raise SystemExit(f"stale Paper fixture: {args.output}")
        print(f"fixture is current: {args.output}")
        return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(f"compiled {len(fixture['responses'])} responses -> {args.output}")


if __name__ == "__main__":
    main()
