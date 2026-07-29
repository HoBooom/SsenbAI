"""Deterministic slot matcher — Python port of frontend/src/lib/verify.ts + cell.ts.

판정 시맨틱 정본은 위 TS 파일들(shared-types.md 참조). LLM·실행·캐시 없음.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .schemas import (
    BlockVerifyResponse,
    CellOutputItem,
    CellVariant,
    Difficulty,
    ErrorOutput,
    LegacyOutputType,
    Stack,
    SlotResult,
    StreamOutput,
    VerifyMeta,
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


# contracts/notebook-cell-outputs.md §6.3 — 레거시 문자열 경로의 error 판정.
# 기존 부분문자열 `"error"` 매칭은 오탐을 낳았다(`relation max error: 0.000000`,
# `Diagnostic Run torch.onnx.export ...`, `credential=<API_KEY> error=timeout`).
# 대소문자 구분 + 행 앵커로 좁힌다. verify.ts와 동일 규칙이어야 한다:
#   /^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):/m
_TRACEBACK_HEADER = "Traceback (most recent call last)"
_ERROR_LINE = re.compile(
    r"^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):", re.MULTILINE
)


def classify_output(static_output: str, intentional_error: bool) -> LegacyOutputType:
    """verify.ts classifyOutput과 동일한 분기 순서.

    `outputs`(typed) 부재 경로에만 쓰인다. chart·table 휴리스틱은 폐기됐다
    (계약 §6.3·§8) — 진짜 표·그림은 저작된 `outputs[]`로만 표현한다.
    """
    if intentional_error:
        return "error"
    if _TRACEBACK_HEADER in static_output:
        return "error"
    if _ERROR_LINE.search(static_output):
        return "error"
    return "stream"


def resolve_outputs(
    variant: CellVariant, intentional_error: bool
) -> list[CellOutputItem]:
    """typed `outputs` ↔ 레거시 `static_output`의 **단일 정규화 지점**.

    contracts/notebook-cell-outputs.md §3-3의 3분기를 그대로 포팅한다
    (frontend/src/lib/verify.ts `resolveOutputs`가 정본).

        1) outputs가 있고 비어있지 않으면 → 그대로 (렌더 정본)
        2) static_output이 공백이 아니면 → [{type: classify(...), text: static_output}]
        3) 그 외 → []

    하위호환 seam이 이 한 곳에만 있어야 한다 — 호출부가 static_output을 직접
    읽지 않도록 유지할 것.
    """
    if variant.outputs:
        return list(variant.outputs)

    text = variant.static_output
    if not text.strip():
        return []

    if classify_output(text, intentional_error) == "error":
        return [ErrorOutput(text=text)]
    return [StreamOutput(text=text)]


def verify_placement(
    cell_id: str,
    difficulty: Difficulty,
    stack: Stack,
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

    # 출력은 정답 배치가 완성된 뒤에만 붙는다(기존 규칙 불변).
    # typed/레거시 분기는 resolve_outputs 한 곳에만 존재한다.
    outputs: list[CellOutputItem] = (
        resolve_outputs(variant, intentional_error) if correct else []
    )

    return BlockVerifyResponse(
        cell_id=cell_id,
        difficulty=difficulty,
        stack=stack,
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
