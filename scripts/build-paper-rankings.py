#!/usr/bin/env python3
"""Build review-ready monthly/yearly Paper ranking snapshots.

Citation counts come from an explicit OpenAlex candidate snapshot.  The script
never publishes content: generated documents stay ``in_review`` until a human
reviewer approves the weekly selections and the derived ranking evidence.
"""

from __future__ import annotations

import argparse
import calendar
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "_workspace" / "content" / "papers"

VENUE_TIERS: tuple[tuple[str, int, tuple[str, ...]], ...] = (
    ("A*", 95, ("neurips", "icml", "iclr", "cvpr", "acl", "aaai", "kdd", "jmlr", "tpami")),
    ("A", 85, ("emnlp", "eccv", "iccv", "naacl", "aistats", "uai", "corl", "rss", "ijcai")),
    ("B", 72, ("coling", "wacv", "iros", "icassp", "acm multimedia", "findings")),
)
INFLUENCE_BASE = {1: 94, 2: 90, 3: 86, 4: 82, 5: 78}
EDITORIAL_BASE = {1: 96, 2: 93, 3: 90, 4: 87, 5: 84}


class RankingError(ValueError):
    pass


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RankingError(f"{path}: JSON을 읽을 수 없습니다: {exc}") from exc
    if not isinstance(value, dict):
        raise RankingError(f"{path}: 최상위 값은 object여야 합니다")
    return value


def citation_percentiles(counts: dict[str, int]) -> dict[str, float]:
    """Return a tie-aware 0..100 percentile of log1p citation counts."""
    if len(counts) == 1:
        return {next(iter(counts)): 100.0}
    logged = {key: math.log1p(value) for key, value in counts.items()}
    ordered = sorted(logged.values())
    result: dict[str, float] = {}
    for key, value in logged.items():
        positions = [index for index, candidate in enumerate(ordered) if candidate == value]
        midrank = sum(positions) / len(positions)
        result[key] = round(midrank / (len(ordered) - 1) * 100, 2)
    return result


def venue_score(venue: str | None) -> tuple[str, int]:
    normalized = (venue or "").lower()
    for tier, score, needles in VENUE_TIERS:
        if any(needle in normalized for needle in needles):
            return tier, score
    if normalized and normalized not in {"arxiv", "preprint"}:
        return "C", 60
    return "unranked", 45


def evidence_scores(item: dict[str, Any], candidate: dict[str, Any]) -> tuple[int, int]:
    """Conservative editorial proxy, bounded by the already reviewed weekly rank."""
    weekly_rank = int(item["weekly_rank"])
    text = " ".join(
        [
            str(candidate.get("abstract", "")),
            str(item.get("weekly_rationale", "")),
            str(item.get("title", "")),
        ]
    ).lower()
    reproducible = any(token in text for token in ("open-source", "open source", "github", "code is available"))
    broad_validation = any(
        token in text
        for token in ("benchmark", "state-of-the-art", "outperform", "multiple datasets", "여러", "폭넓")
    )
    practical = any(
        token in text
        for token in ("efficient", "latency", "cost", "safety", "robust", "배치", "효율", "안전", "비용")
    )
    influence = min(100, INFLUENCE_BASE[weekly_rank] + 2 * reproducible + 2 * broad_validation)
    editorial = min(100, EDITORIAL_BASE[weekly_rank] + 2 * practical)
    return influence, editorial


def period_range(period: str, key: str) -> dict[str, str]:
    if period == "month":
        year, month = map(int, key.split("-"))
        end = calendar.monthrange(year, month)[1]
        return {"start": f"{year:04d}-{month:02d}-01", "end": f"{year:04d}-{month:02d}-{end:02d}"}
    year = int(key)
    return {"start": f"{year:04d}-01-01", "end": f"{year:04d}-12-31"}


def build_document(
    *,
    period: str,
    period_key: str,
    papers: list[dict[str, Any]],
    candidates: dict[str, dict[str, Any]],
    citation_checked_at: str,
    ranking_as_of: str,
    ranking_version: int,
    evaluations: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    counts = {item["id"]: int(candidates[item["id"]].get("citation_count", 0)) for item in papers}
    citation_scores = citation_percentiles(counts)
    weighted: list[tuple[dict[str, Any], dict[str, Any]]] = []

    for item in papers:
        paper_id = item["id"]
        candidate = candidates[paper_id]
        tier, v_score = venue_score(item.get("venue"))
        evaluation = evaluations.get(paper_id, {}).get(period)
        if evaluation is None:
            influence, editorial = evidence_scores(item, candidate)
            qualitative_rationale = "주간 기술 영향·재현성·교육 가치 평가를 기간 기준으로 다시 합산했습니다."
        else:
            influence = float(evaluation["influence_score"])
            editorial = float(evaluation["editorial_score"])
            qualitative_rationale = str(evaluation["rationale"]).strip()
        citation_score = citation_scores[paper_id]
        if period == "month":
            total = 0.35 * citation_score + 0.25 * v_score + 0.25 * influence + 0.15 * editorial
        else:
            total = 0.45 * citation_score + 0.20 * v_score + 0.25 * influence + 0.10 * editorial
        basis = {
            "citation_count": counts[paper_id],
            "metrics_source": "openalex",
            "citation_checked_at": citation_checked_at,
            "venue_tier": tier,
            "venue_score": v_score,
            "influence_score": influence,
            "editorial_score": editorial,
            "total_score": round(total, 2),
            "policy_version": "paper-rank.v1",
            "rationale": (
                f"{qualitative_rationale} OpenAlex 인용 {counts[paper_id]}회와 "
                f"출판처 {tier} 등급을 함께 반영했습니다."
            ),
        }
        weighted.append((item, basis))

    weighted.sort(
        key=lambda pair: (
            -pair[1]["total_score"],
            -pair[1]["citation_count"],
            -date.fromisoformat(pair[0]["paper_published_at"]).toordinal(),
            pair[0]["id"],
        )
    )
    return {
        "schema_version": "paper-ranking.v1",
        "period": period,
        "period_key": period_key,
        "range": period_range(period, period_key),
        "ranking_version": ranking_version,
        "ranking_as_of": ranking_as_of,
        "status": "in_review",
        "review": {"reviewed_at": None, "published_at": None},
        "items": [
            {"paper_id": item["id"], "period_rank": rank, "ranking_basis": basis}
            for rank, (item, basis) in enumerate(weighted, start=1)
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--ranking-as-of", default=date.today().isoformat())
    parser.add_argument("--ranking-version", type=int, default=1)
    parser.add_argument("--evaluations", type=Path)
    args = parser.parse_args()
    if args.ranking_version < 1:
        raise RankingError("ranking-version은 1 이상이어야 합니다")
    if args.ranking_version > 1 and args.evaluations is None:
        raise RankingError("ranking-version 2 이상은 논문별 --evaluations가 필요합니다")

    snapshot = read_json(args.candidates)
    citation_checked_at = snapshot.get("citation_checked_at")
    if not isinstance(citation_checked_at, str):
        raise RankingError("후보 스냅샷에 citation_checked_at이 없습니다")
    candidates: dict[str, dict[str, Any]] = {}
    for issue in snapshot.get("issues", []):
        for candidate in issue.get("candidates", []):
            paper_id = candidate.get("paper_key") or candidate.get("paper_id")
            if paper_id:
                candidates[paper_id] = candidate
    # `backend/scripts/papers_openalex.py metrics`의 정규 출력도 바로 받을 수 있다.
    for candidate in snapshot.get("items", []):
        paper_id = candidate.get("paper_id") or candidate.get("paper_key")
        if paper_id:
            candidates[paper_id] = candidate

    weekly_items: list[dict[str, Any]] = []
    for path in sorted((args.content / "2026").glob("2026-W*.json")):
        doc = read_json(path)
        for item in doc.get("items", []):
            if item["id"] not in candidates:
                raise RankingError(f"{path}: OpenAlex 스냅샷에 없는 id입니다: {item['id']}")
            weekly_items.append(item)
    if len(weekly_items) != 155:
        raise RankingError(f"31주 × 5편이 필요하지만 현재 {len(weekly_items)}편입니다")
    if len({item["id"] for item in weekly_items}) != len(weekly_items):
        raise RankingError("주차 간 paper id 중복이 있습니다")

    evaluations: dict[str, dict[str, Any]] = {}
    if args.evaluations is not None:
        evaluation_doc = read_json(args.evaluations)
        if evaluation_doc.get("schema_version") != "paper-editorial-evaluations.v1":
            raise RankingError("evaluations schema_version이 paper-editorial-evaluations.v1이 아닙니다")
        for entry in evaluation_doc.get("items", []):
            paper_id = entry.get("paper_id")
            if not isinstance(paper_id, str) or paper_id in evaluations:
                raise RankingError(f"evaluations paper_id 누락 또는 중복: {paper_id}")
            for period in ("month", "year"):
                value = entry.get(period)
                if not isinstance(value, dict):
                    raise RankingError(f"{paper_id}: {period} 평가가 없습니다")
                influence_score = value.get("influence_score")
                editorial_score = value.get("editorial_score")
                if not isinstance(influence_score, (int, float)) or not 0 <= influence_score <= 100:
                    raise RankingError(f"{paper_id}: {period} influence_score 범위 위반")
                if not isinstance(editorial_score, (int, float)) or not 0 <= editorial_score <= 100:
                    raise RankingError(f"{paper_id}: {period} editorial_score 범위 위반")
                if not str(value.get("rationale", "")).strip():
                    raise RankingError(f"{paper_id}: {period} rationale가 비어 있습니다")
            evaluations[paper_id] = entry
        paper_ids = {item["id"] for item in weekly_items}
        if set(evaluations) != paper_ids:
            missing = sorted(paper_ids - set(evaluations))
            extra = sorted(set(evaluations) - paper_ids)
            raise RankingError(f"evaluations가 155편 전체와 일치하지 않습니다: missing={missing}, extra={extra}")

    monthly: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in weekly_items:
        monthly[item["paper_published_at"][:7]].append(item)

    documents = [
        build_document(
            period="month",
            period_key=key,
            papers=items,
            candidates=candidates,
            citation_checked_at=citation_checked_at,
            ranking_as_of=args.ranking_as_of,
            ranking_version=args.ranking_version,
            evaluations=evaluations,
        )
        for key, items in sorted(monthly.items())
    ]
    documents.append(
        build_document(
            period="year",
            period_key="2026",
            papers=weekly_items,
            candidates=candidates,
            citation_checked_at=citation_checked_at,
            ranking_as_of=args.ranking_as_of,
            ranking_version=args.ranking_version,
            evaluations=evaluations,
        )
    )

    for document in documents:
        folder = args.content / "rankings" / document["period"]
        folder.mkdir(parents=True, exist_ok=True)
        output = folder / f"{document['period_key']}.v{document['ranking_version']}.json"
        if output.exists():
            raise RankingError(f"기존 순위 스냅샷은 덮어쓸 수 없습니다: {output}")
        output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {len(document['items']):3d} ranks -> {output}")


if __name__ == "__main__":
    main()
