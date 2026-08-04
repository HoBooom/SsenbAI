"""결정론 채점 — 순수 함수(DB/IO 없음, LLM 0, <100ms). 계약: api-spec §8.4·§8.7.3.

score_session(items, answers) → result 코어(dict):
  readiness_pct(균등 가중) · areas(6영역 항상 고정 — 뱅크에 없는 유형은 total 0) ·
  subjects(출제된 과목별 점수) · groups(장 단위 묶음 — 라벨·정렬은 service 소관) ·
  review(문항별 — recommended_lesson 제외: 레슨 조회가 필요해 service가 채움).
"""

from __future__ import annotations

from typing import Any

from app.domains.diagnostics import subjects as subject_registry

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


def grade_block_placement(
    block_placement: dict[str, Any] | None, placed: dict[str, str]
) -> tuple[bool, list[dict[str, Any]]]:
    """블록 배치 채점 — 슬롯을 **전부** 정확히 맞혀야 정답(§8.7.7).

    반환하는 슬롯 표는 결과 리뷰에서 "어느 자리를 어떻게 잘못 채웠나"를 보여 주는 데 쓴다.
    """
    slots = (block_placement or {}).get("slots") or []
    detail = [
        {
            "slot_id": s.get("id"),
            "placed": placed.get(s.get("id")),
            "answer": s.get("answer") or "",
            "note": s.get("note"),
            "correct": placed.get(s.get("id")) == (s.get("answer") or ""),
        }
        for s in slots
    ]
    return (bool(detail) and all(d["correct"] for d in detail)), detail


def score_session(items: list[dict[str, Any]], answers: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """items: 출제 순서의 문항 dict 목록(키: id, item_type, answer_format, stem_md,
    options, block_placement, explanation_md, concept_tags, gap_tag?).
    answers: {item_id(str): {"option_id"?: str, "slot_values"?: {slot_id: value}}}.
    전 문항의 답이 있어야 한다(검증은 service 소관 — 여기서는 KeyError로 방어).
    """
    area_counts = {t: {"correct": 0, "total": 0} for t in ITEM_TYPES}
    subject_counts: dict[str, dict[str, int]] = {}
    group_counts: dict[str, dict[str, Any]] = {}
    review: list[dict[str, Any]] = []
    n_correct = 0

    for item in items:
        item_id = str(item["id"])
        given = answers[item_id]
        is_block = item.get("answer_format") == "block_placement"

        chosen: dict[str, Any]
        correct_opt: dict[str, Any] | None
        slot_detail: list[dict[str, Any]] | None = None
        if is_block:
            placed = given.get("slot_values") or {}
            is_correct, slot_detail = grade_block_placement(item.get("block_placement"), placed)
            correct_opt = None
            chosen = {"id": "blocks", "body_md": ""}
        else:
            chosen_id = given["option_id"]
            options = {o["id"]: o for o in (item.get("options") or [])}
            chosen = options[chosen_id]
            correct_opt = correct_option_of(item)
            is_correct = chosen_id == correct_opt["id"]

        n_correct += is_correct
        # concept_check(레슨 점검 문항)은 6영역 어디에도 속하지 않는다 — 준비도에는
        # 세지만 영역 막대에는 넣지 않는다(진단 6유형은 판단력 축이라 결이 다르다).
        area = area_counts.get(item["item_type"])
        if area is not None:
            area["total"] += 1
            area["correct"] += is_correct

        subject = item.get("subject")
        if subject:
            sc = subject_counts.setdefault(subject, {"correct": 0, "total": 0})
            sc["total"] += 1
            sc["correct"] += is_correct

            # 장(레슨) 단위 묶음이 강·약점의 기본 단위다. 레슨이 아직 없는 과목
            # (dl·llm·mlops)은 과목 자체를 한 덩어리로 본다(§8.7.3).
            key = item.get("binds_lesson") or subject
            g = group_counts.setdefault(
                key,
                {"key": key, "subject": subject, "correct": 0, "total": 0, "gap_tags": []},
            )
            g["total"] += 1
            g["correct"] += is_correct
            if not is_correct:
                tag = item.get("gap_tag") or (item.get("concept_tags") or [None])[0]
                if tag and tag not in g["gap_tags"]:
                    g["gap_tags"].append(tag)

        review.append(
            {
                "item_id": item_id,
                "item_type": item["item_type"],
                "answer_format": item.get("answer_format") or "single_choice",
                "stem_md": item["stem_md"],
                "correct": is_correct,
                "chosen_option": {
                    "id": chosen["id"],
                    "body_md": chosen.get("body_md") or "",
                    "explanation_md": chosen.get("explanation_md") or "",
                },
                # 블록 배치는 "고른 보기"가 없다 — 대신 슬롯별 배치·정답 표를 싣는다.
                "block_review": (
                    {
                        "slots": slot_detail,
                        "solution": (item.get("block_placement") or {}).get("full_solution") or "",
                        "static_output": (item.get("block_placement") or {}).get("static_output"),
                    }
                    if is_block
                    else None
                ),
                "correct_option": (
                    {"id": correct_opt["id"], "body_md": correct_opt["body_md"]}
                    if correct_opt
                    else None
                ),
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
        # 레지스트리 순서 고정 — 출제된 과목만(§8.7.3)
        "subjects": [
            {
                "subject": s.key,
                "label": s.label,
                "correct": subject_counts[s.key]["correct"],
                "total": subject_counts[s.key]["total"],
                "pct": _pct(subject_counts[s.key]["correct"], subject_counts[s.key]["total"]),
            }
            for s in subject_registry.SUBJECTS
            if s.key in subject_counts
        ],
        # 라벨(레슨 제목)과 정렬은 레슨 조회가 필요해 service가 마무리한다.
        "groups": [
            {**g, "pct": _pct(g["correct"], g["total"])} for g in group_counts.values()
        ],
        "review": review,
    }


def split_groups(
    groups: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """묶음 → (강점, 약점). 기준은 api-spec §8.7.3.

    강점은 "우연히 한 문제 맞은 것"을 제외하려고 total ≥ 2를 요구하고, 약점은
    한 문항만 틀려도 학습자에게 알릴 값이 있어 그 문턱을 두지 않는다.
    """
    strengths = sorted(
        (g for g in groups if g["total"] >= 2 and g["pct"] >= 70),
        key=lambda g: (-g["pct"], -g["total"]),
    )[:4]
    weaknesses = sorted(
        (g for g in groups if g["pct"] < 70),
        key=lambda g: (g["pct"], -(g["total"] - g["correct"])),
    )[:5]
    return strengths, weaknesses
