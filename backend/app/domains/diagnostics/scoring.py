"""결정론 채점 — 순수 함수(DB/IO 없음, LLM 0, <100ms). 계약: api-spec §8.4.

score_session(items, answers) → result 코어(dict):
  readiness_pct(균등 가중) · areas(6영역 항상 고정 — 뱅크에 없는 유형은 total 0) ·
  review(문항별 — recommended_lesson 제외: 레슨 조회가 필요해 service가 채움).
"""

from __future__ import annotations

from typing import Any

ITEM_TYPES: tuple[str, ...] = (
    "math_model_link",
    "code_reading",
    "data_eval_judgment",
    "ai_code_verification",
    "next_prompt_choice",
    "pipeline_judgment",
)

# 서버 제공 한글 영역명(프론트 하드코딩 금지 — shared-types.md)
AREA_LABELS: dict[str, str] = {
    "math_model_link": "수학-모델 연결",
    "code_reading": "코드 읽기",
    "data_eval_judgment": "데이터·평가 판단",
    "ai_code_verification": "AI 코드 검증",
    "next_prompt_choice": "다음 프롬프트 선택",
    "pipeline_judgment": "실무 파이프라인 판단",
}


def correct_option_of(item: dict[str, Any]) -> dict[str, Any]:
    """single_choice 정답 옵션 — correct:true 정확히 1개 강제(위반 시 ValueError)."""
    corrects = [o for o in (item.get("options") or []) if o.get("correct") is True]
    if len(corrects) != 1:
        raise ValueError(
            f"item {item.get('item_key', item.get('id'))}: correct:true 옵션이 "
            f"{len(corrects)}개 — single_choice는 정확히 1개여야 합니다"
        )
    return corrects[0]


def _pct(correct: int, total: int) -> int:
    return round(100 * correct / total) if total else 0


def score_session(items: list[dict[str, Any]], answers: dict[str, str]) -> dict[str, Any]:
    """items: 출제 순서의 문항 dict 목록(키: id, item_type, stem_md, options,
    explanation_md, concept_tags, gap_tag?). answers: {item_id(str): option_id}.
    전 문항의 답이 있어야 한다(검증은 service 소관 — 여기서는 KeyError로 방어).
    """
    area_counts = {t: {"correct": 0, "total": 0} for t in ITEM_TYPES}
    review: list[dict[str, Any]] = []
    n_correct = 0

    for item in items:
        item_id = str(item["id"])
        chosen_id = answers[item_id]
        options = {o["id"]: o for o in (item.get("options") or [])}
        chosen = options[chosen_id]
        correct_opt = correct_option_of(item)
        is_correct = chosen_id == correct_opt["id"]

        n_correct += is_correct
        area = area_counts[item["item_type"]]
        area["total"] += 1
        area["correct"] += is_correct

        review.append(
            {
                "item_id": item_id,
                "item_type": item["item_type"],
                "stem_md": item["stem_md"],
                "correct": is_correct,
                "chosen_option": {
                    "id": chosen["id"],
                    "body_md": chosen["body_md"],
                    "explanation_md": chosen.get("explanation_md") or "",
                },
                "correct_option": {"id": correct_opt["id"], "body_md": correct_opt["body_md"]},
                "explanation_md": item.get("explanation_md") or "",
                # 오답 문항의 뱅크 gap_tag 문안("행렬곱 shape" 등) — 부재 시 concept_tags[0]
                # 폴백, 정답이면 null (api-spec §8.4)
                "gap_tag": (
                    (item.get("gap_tag") or (item.get("concept_tags") or [None])[0])
                    if not is_correct
                    else None
                ),
            }
        )

    return {
        "readiness_pct": _pct(n_correct, len(items)),
        "areas": [
            {
                "item_type": t,
                "label": AREA_LABELS[t],
                "correct": c["correct"],
                "total": c["total"],
                "pct": _pct(c["correct"], c["total"]),
            }
            for t, c in area_counts.items()
        ],
        "review": review,
    }
