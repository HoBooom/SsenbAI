"""F-PAPER-001 테스트 전용 최소 content-as-code 생성기."""

from __future__ import annotations

import json
from pathlib import Path

from app.domains.papers.content import PaperContentCatalog, load_paper_content


def weekly_doc(
    *,
    issue_key: str = "2027-W01",
    start: str = "2027-01-04",
    end: str = "2027-01-10",
    status: str = "published",
) -> dict:
    checked = "2027-01-11T00:00:00+00:00"
    return {
        "schema_version": "paper-weekly.v2",
        "issue_key": issue_key,
        "range": {"start": start, "end": end},
        "status": status,
        "content_version": 1,
        "review": {
            "reviewed_at": checked if status in {"approved", "published"} else None,
            "published_at": checked if status == "published" else None,
        },
        "items": [
            {
                "id": f"arxiv:2701.0000{rank}",
                "title": f"Paper {rank}",
                "title_ko": f"논문 {rank}",
                "authors": [f"Author {rank}"],
                "paper_published_at": start,
                "identifiers": {
                    "doi": None,
                    "openalex_id": None,
                    "arxiv_id": f"2701.0000{rank}",
                },
                "primary_publication": {
                    "publication_type": "preprint",
                    "review_status": "preprint",
                    "venue": "arXiv",
                    "publisher": None,
                    "publication_date": start,
                    "doi": None,
                    "landing_url": f"https://arxiv.org/abs/2701.0000{rank}",
                    "landing_url_kind": "arxiv",
                    "access_status": "free",
                    "license_code": "arxiv-nonexclusive",
                    "license_url": None,
                    "license_checked_at": checked,
                    "metadata_source": "arxiv",
                    "metadata_checked_at": checked,
                    "review_evidence_url": None,
                },
                "alternate_links": [],
                "weekly_rank": rank,
                "weekly_rationale": f"주간 선정 근거 {rank}",
                "tldr": [
                    f"문제와 배경 요약 {rank}입니다.",
                    f"핵심 접근 방법 요약 {rank}입니다.",
                    f"실험과 결과 요약 {rank}입니다.",
                    f"의미와 활용 요약 {rank}입니다.",
                ],
                "related_lesson": None,
            }
            for rank in range(1, 6)
        ],
    }


def month_ranking_doc(*, status: str = "published", ranking_version: int = 1) -> dict:
    checked = "2027-08-02T00:00:00+00:00"  # 과거 월을 현재 인용수로 재평가
    return {
        "schema_version": "paper-ranking.v1",
        "period": "month",
        "period_key": "2027-01",
        "range": {"start": "2027-01-01", "end": "2027-01-31"},
        "ranking_version": ranking_version,
        "ranking_as_of": "2027-08-02",
        "status": status,
        "review": {
            "reviewed_at": checked if status in {"approved", "published"} else None,
            "published_at": checked if status == "published" else None,
        },
        "items": [
            {
                "paper_id": f"arxiv:2701.0000{rank}",
                "period_rank": rank,
                "ranking_basis": {
                    "citation_count": 60 - rank,
                    "metrics_source": "openalex",
                    "citation_checked_at": checked,
                    "venue_tier": "unranked",
                    "venue_score": 45,
                    "influence_score": 91 - rank,
                    "editorial_score": 86 - rank,
                    "total_score": 96 - rank,
                    "policy_version": "paper-rank.v1",
                    "rationale": f"월간 순위 근거 {rank}",
                },
            }
            for rank in range(1, 6)
        ],
    }


def write_catalog(
    root: Path,
    *,
    weekly: dict | None = None,
    ranking: dict | list[dict] | None = None,
) -> PaperContentCatalog:
    weekly = weekly or weekly_doc()
    weekly_path = root / "papers" / weekly["range"]["start"][:4] / f"{weekly['issue_key']}.json"
    weekly_path.parent.mkdir(parents=True, exist_ok=True)
    weekly_path.write_text(json.dumps(weekly, ensure_ascii=False), encoding="utf-8")
    rankings = ranking if isinstance(ranking, list) else ([ranking] if ranking is not None else [])
    for ranking_doc in rankings:
        ranking_path = (
            root
            / "papers"
            / "rankings"
            / ranking_doc["period"]
            / f"{ranking_doc['period_key']}.v{ranking_doc['ranking_version']}.json"
        )
        ranking_path.parent.mkdir(parents=True, exist_ok=True)
        ranking_path.write_text(json.dumps(ranking_doc, ensure_ascii=False), encoding="utf-8")
    return load_paper_content(root)
