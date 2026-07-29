"""Pydantic schemas — 1:1 with frontend/src/lib/types.ts (snake_case, MVP contract).

정본: _workspace/contracts/shared-types.md + api-spec.md §3 (Engine).
"""
from __future__ import annotations

from typing import Annotated, Literal, Optional, Union

from pydantic import BaseModel, Field, model_serializer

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
# contracts/notebook-cell-outputs.md §6.3 — `chart` 제거, `image` 추가.
# 이는 FE/Engine 내부 타입이며 콘텐츠 스키마 필드가 아니다.
OutputType = Literal["stream", "table", "image", "error"]

# 레거시 문자열 경로(`outputs` 부재)에서 classify_output이 낼 수 있는 타입.
# 계약 §8: table/chart 휴리스틱 폐기 → stream|error 2종으로 축소.
LegacyOutputType = Literal["stream", "error"]

# 표 셀 값 — JSON 원시형만(중첩 객체 금지).
TableCellValue = Union[str, bool, int, float, None]


class _OmitNoneModel(BaseModel):
    """None인 선택 필드를 직렬화에서 생략한다.

    계약 §8의 TS 타입이 `ename?: string`(optional)이므로 `null`을 내보내면
    경계면이 어긋난다. `SlotResult.placed`처럼 `null`이 의미를 갖는 필드에는
    적용하지 않는다 — 그래서 전역 exclude_none이 아니라 모델 단위 믹스인이다.
    """

    @model_serializer(mode="wrap")
    def _omit_none(self, handler):  # type: ignore[no-untyped-def]
        return {k: v for k, v in handler(self).items() if v is not None}


class Slot(BaseModel):
    id: str
    answer: str


class BlockSplit(BaseModel):
    blocks: list[str]


# ---------- typed cell outputs (contracts/notebook-cell-outputs.md §2.2·§8) ----------


class StreamOutput(BaseModel):
    type: Literal["stream"] = "stream"
    text: str


class ErrorOutput(_OmitNoneModel):
    type: Literal["error"] = "error"
    text: str
    ename: Optional[str] = None
    evalue: Optional[str] = None


class TableTruncated(_OmitNoneModel):
    rows_total: int
    cols_total: Optional[int] = None


class TableOutput(_OmitNoneModel):
    type: Literal["table"] = "table"
    columns: list[str]
    rows: list[list[TableCellValue]]
    index: Optional[list[str]] = None
    dtypes: Optional[list[str]] = None
    caption: Optional[str] = None
    truncated: Optional[TableTruncated] = None


class ImageOutput(_OmitNoneModel):
    type: Literal["image"] = "image"
    src: str
    alt: str
    width: int
    height: int
    source: str
    caption: Optional[str] = None


CellOutputItem = Annotated[
    Union[StreamOutput, TableOutput, ImageOutput, ErrorOutput],
    Field(discriminator="type"),
]


class CellVariant(BaseModel):
    full_solution: str
    slots: list[Slot]
    block_split: BlockSplit
    distractors: Optional[list[str]] = None
    static_output: str
    # [additive 2026-07-29] 구조화 출력. 존재하면 렌더 정본, 부재면 static_output 폴백.
    outputs: Optional[list[CellOutputItem]] = None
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


# 하위호환 별칭 — 기존 `VerifyOutput{type,text}`는 StreamOutput/ErrorOutput에 흡수된다
# (구조 동형). 기존 소비자는 type=="stream"|"error" 원소에서 .text를 그대로 읽는다.
VerifyOutput = CellOutputItem


class VerifyMeta(BaseModel):
    deterministic: Literal[True] = True
    llm_cost_usd: Literal[0] = 0


class BlockVerifyResponse(BaseModel):
    cell_id: str
    difficulty: Difficulty
    stack: Stack
    correct: bool
    slot_results: list[SlotResult]
    # correct일 때만 비어있지 않다(기존 규칙 불변). 레거시 변형이면
    # [{type:"stream"|"error", text}] — 오늘과 동형.
    outputs: list[CellOutputItem]
    reveal_on_complete: bool
    meta: VerifyMeta = VerifyMeta()
