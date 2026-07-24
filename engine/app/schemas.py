"""Pydantic schemas — 1:1 with frontend/src/lib/types.ts (snake_case, MVP contract).

정본: _workspace/contracts/shared-types.md + api-spec.md §3 (Engine).
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel

Difficulty = Literal["easy", "medium", "hard"]
Stack = Literal[
    "python",
    "numpy",
    "pandas",
    "sql",
    "matplotlib",
    "seaborn",
    "sklearn",
    "xgboost",
    "pytorch",
    "torchvision",
    "transformers",
    "openai_compat_api",
    "diffusers",
    "gymnasium",
    "dockerfile",
    "yaml",
    "cli",
    "onnx",
    "cpp",
    # 보존 전용 — 신규 저작 금지(content-schema §4.0). 엔진은 stack을 판정에 쓰지 않고
    # echo만 하므로, 보존된 변형의 블록 정합을 회귀 검증할 수 있도록 enum에 등록한다.
    "tensorflow",
]
OutputType = Literal["stream", "table", "chart", "error"]


class Slot(BaseModel):
    id: str
    answer: str


class BlockSplit(BaseModel):
    blocks: list[str]


class CellVariant(BaseModel):
    full_solution: str
    slots: list[Slot]
    block_split: BlockSplit
    distractors: Optional[list[str]] = None
    static_output: str
    reveal_on_complete: bool
    hints: Optional[list[str]] = None


class ValidateRequest(BaseModel):
    cell_id: str
    difficulty: Difficulty
    stack: Stack
    intentional_error: bool
    variant: CellVariant
    placements: list[str]


class SlotResult(BaseModel):
    slot_id: str
    placed: Optional[str]
    correct: bool


class VerifyOutput(BaseModel):
    type: OutputType
    text: str


class VerifyMeta(BaseModel):
    deterministic: Literal[True] = True
    llm_cost_usd: Literal[0] = 0


class BlockVerifyResponse(BaseModel):
    cell_id: str
    difficulty: Difficulty
    stack: Stack
    correct: bool
    slot_results: list[SlotResult]
    outputs: list[VerifyOutput]
    reveal_on_complete: bool
    meta: VerifyMeta = VerifyMeta()
