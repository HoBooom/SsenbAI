"""Deterministic slot matcher — Python port of frontend/src/lib/verify.ts + cell.ts.

판정 시맨틱 정본은 위 TS 파일들(shared-types.md 참조). LLM·실행·캐시 없음.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .schemas import (
    BlockVerifyResponse,
    CellVariant,
    Difficulty,
    Framework,
    OutputType,
    SlotResult,
    VerifyMeta,
    VerifyOutput,
)

_WS = re.compile(r"\s+")


def normalize(s: str) -> str:
    """연속 공백(개행 포함) → 단일 공백, trim. (verify.ts normalize)"""
    return _WS.sub(" ", s).strip()


def is_whole_cell(variant: CellVariant) -> bool:
    """slots가 1개이고 그 answer가 full_solution 전체와 같으면 whole-cell(hard) 모드."""
    return (
        len(variant.slots) == 1
        and variant.slots[0].answer.strip() == variant.full_solution.strip()
    )


@dataclass(frozen=True)
class DropPosition:
    key: str
    expected: str


def get_positions(variant: CellVariant) -> list[DropPosition]:
    """whole-cell이면 block_split.blocks 순서(키 cell#{i}), 아니면 slots(키 id)."""
    if is_whole_cell(variant):
        return [
            DropPosition(key=f"cell#{i}", expected=b)
            for i, b in enumerate(variant.block_split.blocks)
        ]
    return [DropPosition(key=s.id, expected=s.answer) for s in variant.slots]


def classify_output(static_output: str, intentional_error: bool) -> OutputType:
    """verify.ts classifyOutput과 동일한 분기 순서."""
    if intentional_error:
        return "error"
    t = static_output.lower()
    if "traceback" in t or "error" in t:
        return "error"
    if "[matplotlib figure]" in t or "chart" in t or "곡선" in t:
        return "chart"
    # tabular if multiple lines share a column separator
    lines = [l for l in static_output.split("\n") if l]
    if len(lines) >= 2 and all("|" in l for l in lines):
        return "table"
    return "stream"


def verify_placement(
    cell_id: str,
    difficulty: Difficulty,
    framework: Framework,
    variant: CellVariant,
    intentional_error: bool,
    placements: list[str],
) -> BlockVerifyResponse:
    """verify.ts verifyPlacement과 동일 판정. 순수 비교 — 부수효과 없음."""
    positions = get_positions(variant)

    slot_results: list[SlotResult] = []
    for i, pos in enumerate(positions):
        placed = placements[i] if i < len(placements) else None
        correct = placed is not None and normalize(placed) == normalize(pos.expected)
        slot_results.append(SlotResult(slot_id=pos.key, placed=placed, correct=correct))

    correct = len(slot_results) > 0 and all(r.correct for r in slot_results)

    # static_output is only attached once the placement is correct.
    outputs: list[VerifyOutput] = (
        [
            VerifyOutput(
                type=classify_output(variant.static_output, intentional_error),
                text=variant.static_output,
            )
        ]
        if correct
        else []
    )

    return BlockVerifyResponse(
        cell_id=cell_id,
        difficulty=difficulty,
        framework=framework,
        correct=correct,
        slot_results=slot_results,
        outputs=outputs,
        reveal_on_complete=variant.reveal_on_complete,
        meta=VerifyMeta(),
    )


def validate_content(variant: CellVariant, difficulty: Difficulty) -> list[str]:
    """콘텐츠 정합 규칙. 위반 사유 리스트 반환(빈 리스트 = 정합).

    content-schema §8 규칙 6: block_split.blocks를 정답 순서로 결합하면
    slots 정답 토큰을 포함해 full_solution을 재구성해야 한다.
    - whole-cell(hard) 모드: " ".join(blocks) ≒ full_solution (공백 정규화 비교)
    - slot 모드(easy/medium): blocks == slots의 answer(팔레트 = 슬롯 채움 블록)이고
      각 블록이 full_solution 안에 존재해야 함(재구성 포함 관계)
    """
    violations: list[str] = []
    blocks = variant.block_split.blocks

    if is_whole_cell(variant):
        joined = " ".join(normalize(b) for b in blocks)
        if joined != normalize(variant.full_solution):
            violations.append(
                "block_split.blocks joined (whitespace-normalized) != full_solution"
            )
    else:
        if [normalize(b) for b in blocks] != [
            normalize(s.answer) for s in variant.slots
        ]:
            violations.append(
                "slot mode: block_split.blocks != slots answers "
                "(whitespace-normalized, in order)"
            )
        else:
            full = normalize(variant.full_solution)
            for i, b in enumerate(blocks):
                if normalize(b) not in full:
                    violations.append(
                        f"slot mode: block[{i}] not found in full_solution "
                        "(cannot reconstruct)"
                    )

    n_blocks = len(variant.block_split.blocks)
    n_distractors = len(variant.distractors) if variant.distractors else 0
    if difficulty == "medium":
        if n_distractors != n_blocks:
            violations.append(
                f"medium requires len(distractors) == len(blocks): "
                f"{n_distractors} != {n_blocks}"
            )
    else:  # easy / hard
        if n_distractors > 0:
            violations.append(
                f"{difficulty} must not have distractors (got {n_distractors})"
            )

    return violations
