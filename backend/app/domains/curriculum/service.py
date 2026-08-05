"""F-LEARN-001: 콘텐츠 문서 직렬화 (api-spec.md §2 — DB에서 content-schema 문서 재조립).

원본 보존 규칙: JSONB(concept/applied)는 그대로, notebook은 cells+cell_variants에서
재조립하되 원본에 없던 optional 키(distractors/hints)는 응답에서도 생략한다
(픽스처와 deep-equal 보장 — 시드 왕복 검증이 이를 assert).
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.domains.auth.permissions import can_read_unpublished
from app.domains.curriculum.models import (
    Cell,
    CellVariant,
    CodeDictionaryOverride,
    Course,
    Lesson,
    Notebook,
    Track,
)
from app.domains.curriculum.schemas import (
    IMPLEMENTATION_ROLES,
    PRESERVED_ONLY_STACKS,
    STACKS,
)
from app.domains.curriculum.writer import write_notebook_cells
from app.domains.ops.models import AuditLog, NewsItem
from app.domains.users.models import User
from app.shared.errors import ApiError

DIFFICULTY_ORDER = ("easy", "medium", "hard")

# MVP: manifest는 콘텐츠 픽스처(lesson.json)와 동일하게 재구성 — 레슨 유형별 조건부
# (개념 전용 레슨은 concept+notes만, 실습형은 notebook/golden 포함, applied/viz는 존재 시)
def _lesson_manifest(lesson: Lesson, has_notebook: bool) -> dict[str, str]:
    manifest: dict[str, str] = {"concept": "concept.json"}
    if has_notebook:
        manifest["notebook"] = "notebook.json"
    if lesson.applied is not None:
        manifest["applied"] = "applied.json"
    if lesson.viz_index is not None:
        manifest["visualizations"] = "visualizations/index.json"
    # 노트북 존재가 아니라 **실제 골든 자산 존재**가 조건이다(0012). MVP 신규 레슨은
    # golden/을 두지 않으므로 선언되지 않는다 — 없는 디렉터리를 선언하면 왕복 검증이 깨진다.
    if lesson.has_golden:
        manifest["golden"] = "golden/"
    manifest["notes"] = "notes.md"
    return manifest


def viz_csp(lesson: Lesson, viz_id: str) -> str | None:
    """viz index의 sandbox.csp 선언(content-schema §6) — 에셋 응답 헤더로 전달."""
    for item in (lesson.viz_index or {}).get("items", []):
        if item.get("id") == viz_id:
            return (item.get("sandbox") or {}).get("csp")
    return None


# ---------- 조회 가드 ----------

async def get_visible_lesson(db: AsyncSession, lesson_key: str, user: User | None) -> Lesson:
    """learner/비인증은 published만 — 아니면 404 LESSON_NOT_FOUND (api-spec §2).

    notebook 관계를 즉시 로드한다 — lesson_doc의 manifest 재구성(개념 전용 여부)에 필요.
    """
    lesson = await db.scalar(
        select(Lesson)
        .options(selectinload(Lesson.notebook))
        .where(Lesson.lesson_id == lesson_key, Lesson.deleted_at.is_(None))
    )
    if lesson is None or (lesson.status != "published" and not can_read_unpublished(user)):
        raise ApiError(404, "LESSON_NOT_FOUND", f"레슨을 찾을 수 없습니다: {lesson_key}")
    return lesson


# ---------- curriculum.v1 ----------

def _lesson_ref(lesson: Lesson) -> dict[str, Any]:
    ref: dict[str, Any] = {
        "slug": lesson.slug,
        "title": lesson.title,
        "is_model_lesson": lesson.is_model_lesson,
        "prerequisites": lesson.prerequisites,
        "status": lesson.status,
    }
    if lesson.description:  # 픽스처에 없던 빈 description은 키 생략 (types.ts optional)
        ref["description"] = lesson.description
    # 커리큘럼 표시용 선택 필드(F-CURR-001, math 트랙) — 원본에 있을 때만 포함(왕복 무손실)
    if lesson.curriculum_tags is not None:
        ref["tags"] = lesson.curriculum_tags
    if lesson.key_concepts is not None:
        ref["key_concepts"] = lesson.key_concepts
    if lesson.ai_links is not None:
        ref["ai_links"] = lesson.ai_links
    if lesson.sub_topics is not None:
        ref["sub_topics"] = lesson.sub_topics
    return ref


async def get_curriculum_doc(db: AsyncSession) -> dict[str, Any]:
    tracks = (await db.scalars(select(Track).order_by(Track.position))).all()
    courses = (await db.scalars(select(Course).order_by(Course.position))).all()
    lessons = (
        await db.scalars(
            select(Lesson).where(Lesson.deleted_at.is_(None)).order_by(Lesson.position)
        )
    ).all()

    lessons_by_course: dict[UUID, list[Lesson]] = {}
    for lesson in lessons:
        lessons_by_course.setdefault(lesson.course_id, []).append(lesson)
    courses_by_track: dict[UUID, list[Course]] = {}
    for course in courses:
        courses_by_track.setdefault(course.track_id, []).append(course)

    return {
        "schema_version": "curriculum.v1",
        "tracks": [
            {
                "id": track.track_key,
                "title": track.title,
                "levels": [
                    {
                        "level": course.level,
                        "title": course.title,
                        "lessons": [
                            _lesson_ref(l) for l in lessons_by_course.get(course.id, [])
                        ],
                    }
                    for course in courses_by_track.get(track.id, [])
                ],
            }
            for track in tracks
        ],
    }


# ---------- lesson.v1 ----------

def qualify_prerequisites(track_key: str, prerequisites: list[str]) -> list[str]:
    """curriculum 단축형("slug") → lesson metadata 정규형("{track}.{slug}")."""
    return [p if "." in p else f"{track_key}.{p}" for p in prerequisites]


def lesson_doc(lesson: Lesson, viewer: User | None = None) -> dict[str, Any]:
    track_key = lesson.lesson_id.split(".", 1)[0]
    metadata: dict[str, Any] = {
        "track": track_key,
        "level": lesson.level,
        "title": lesson.title,
        "slug": lesson.slug,
        "prerequisites": qualify_prerequisites(track_key, lesson.prerequisites),
        "tags": lesson.tags,
        "is_model_lesson": lesson.is_model_lesson,
        "content_version": lesson.content_version,
        "status": lesson.status,
    }
    # "관련 개념 같이보기"(0014) — 픽스처에 있을 때만 포함(왕복 무손실, 픽스처 키 순서는
    # prerequisites 뒤이지만 deep-diff는 값 비교라 삽입 위치는 자유)
    if lesson.related_lessons is not None:
        metadata["related_lessons"] = lesson.related_lessons
    # 낙관적 잠금 토큰: 편집 권한 사용자(instructor+)에게만 노출(학습자/비인증 응답은 픽스처 동형 유지).
    if can_read_unpublished(viewer) and lesson.updated_at is not None:
        metadata["updated_at"] = lesson.updated_at.isoformat()
    return {
        "schema_version": "lesson.v1",
        "lesson_id": lesson.lesson_id,
        "metadata": metadata,
        "manifest": _lesson_manifest(lesson, has_notebook=lesson.notebook is not None),
    }


# ---------- notebook.v1 ----------

# typed 출력 원소의 정준 키 순서(계약 notebook-cell-outputs.md §2.2 예시 순서).
#
# **왜 필요한가**: PostgreSQL JSONB는 객체 키를 (길이, 바이트) 순으로 재정렬해 저장한다.
# 저작 원문 `{"type":"stream","text":…}`가 읽을 때 `{"text":…,"type":"stream"}`로 돌아온다
# ("text"/"type" 동률 길이 → 알파벳). 변형 수준 키 순서는 `variant_to_dict`가 파이썬에서
# 조립하므로 안전하지만(§7.1), **배열 원소 내부**는 DB가 정한다. 정규화하지 않으면 typed
# 저작분의 git dual-write 내보내기가 저작 파일과 바이트 불일치한다(deep_diff는 dict 비교라
# 통과하므로 조용히 샌다). 레거시 1037 변형은 `outputs`가 없어 이 경로를 타지 않는다.
_OUTPUT_KEY_ORDER: dict[str, tuple[str, ...]] = {
    "stream": ("type", "text"),
    "table": ("type", "columns", "rows", "index", "dtypes", "caption", "truncated"),
    "image": ("type", "src", "alt", "width", "height", "source", "caption"),
    "error": ("type", "text", "ename", "evalue"),
}


def _canonical_outputs(outputs: Any) -> Any:
    """`outputs[]` 원소의 키를 계약 §2.2 순서로 되돌린다(미지 키는 뒤에 원순서 보존)."""
    if not isinstance(outputs, list):
        return outputs
    out: list[Any] = []
    for item in outputs:
        if not isinstance(item, dict):
            out.append(item)
            continue
        order = _OUTPUT_KEY_ORDER.get(item.get("type"))
        if order is None:  # 미지 타입 — 검증이 막지만 직렬화는 손대지 않는다
            out.append(item)
            continue
        ordered = {k: item[k] for k in order if k in item}
        ordered.update({k: v for k, v in item.items() if k not in ordered})
        out.append(ordered)
    return out


def variant_to_dict(variant: CellVariant) -> dict[str, Any]:
    """CellVariant 행 → 원본 variant dict (optional 키는 값이 있을 때만 포함)."""
    d: dict[str, Any] = {
        "full_solution": variant.full_solution,
        "slots": variant.slots,
        "block_split": variant.block_split,
    }
    if variant.distractors is not None:
        d["distractors"] = variant.distractors
    d["static_output"] = variant.static_output
    # [additive 2026-07-29] typed 출력은 static_output 직후·reveal_on_complete 직전
    # (계약 notebook-cell-outputs.md §7.1 정준 키 순서). **값이 있을 때만 키 방출** —
    # distractors/hints와 동일 패턴이며 이것이 시드 왕복 deep-diff==0의 보존 지점이다.
    if variant.outputs is not None:
        d["outputs"] = _canonical_outputs(variant.outputs)
    d["reveal_on_complete"] = variant.reveal_on_complete
    if variant.hints is not None:
        d["hints"] = variant.hints
    return d


async def get_notebook_doc(
    db: AsyncSession, lesson: Lesson, viewer: User | None = None
) -> dict[str, Any]:
    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    if notebook is None:
        raise ApiError(404, "NOTEBOOK_NOT_FOUND", f"노트북이 없습니다: {lesson.lesson_id}")

    cells = (
        await db.scalars(
            select(Cell)
            .where(Cell.notebook_id == notebook.id, Cell.deleted_at.is_(None))
            .order_by(Cell.position)
        )
    ).all()
    # cell_id → archived 여부 → 구현키(stack) → {role, position, variants{difficulty: dict}}
    impls_by_cell: dict[UUID, dict[bool, dict[str, dict[str, Any]]]] = {}
    if cells:
        variants = (
            await db.scalars(
                select(CellVariant)
                .where(CellVariant.cell_id.in_([c.id for c in cells]))
                # 구현 표시 순서는 상수가 아니라 저작 데이터가 결정한다(FRAMEWORK_ORDER 폐기).
                .order_by(CellVariant.position, CellVariant.stack)
            )
        ).all()
        for v in variants:
            bucket = impls_by_cell.setdefault(v.cell_id, {}).setdefault(bool(v.archived), {})
            impl = bucket.setdefault(
                v.stack, {"stack": v.stack, "role": v.role, "position": v.position, "variants": {}}
            )
            impl["variants"][v.difficulty] = variant_to_dict(v)

    def _impl_list(bucket: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for impl in sorted(bucket.values(), key=lambda i: (i["position"], i["stack"])):
            out.append(
                {
                    "stack": impl["stack"],
                    "role": impl["role"],
                    "variants": {
                        d: impl["variants"][d] for d in DIFFICULTY_ORDER if d in impl["variants"]
                    },
                }
            )
        return out

    out_cells: list[dict[str, Any]] = []
    for cell in cells:
        if cell.type == "markdown":
            out_cells.append({"id": cell.cell_key, "type": "markdown", "source": cell.source})
            continue
        buckets = impls_by_cell.get(cell.id, {})
        doc: dict[str, Any] = {
            "id": cell.cell_key,
            "type": "code",
            "intentional_error": cell.intentional_error,
            "learning_objective": cell.learning_objective,
            "implementations": _impl_list(buckets.get(False, {})),
        }
        # archived 행이 1개 이상일 때만 키를 넣는다(없으면 생략 — 왕복 diff 보호).
        archived = _impl_list(buckets.get(True, {}))
        if archived:
            doc["archived_implementations"] = archived
        out_cells.append(doc)
    out: dict[str, Any] = {"schema_version": notebook.schema_version, "cells": out_cells}
    # 낙관적 잠금 토큰(D-A/D-D): 개념과 **분리된** notebooks.updated_at을, 편집 권한자에게만
    # 노출한다. viewer=None(시드 왕복 검증·git export)에는 키가 붙지 않아야 픽스처와 deep-equal.
    if can_read_unpublished(viewer) and notebook.updated_at is not None:
        out["updated_at"] = notebook.updated_at.isoformat()
    return out


# ---------- news.v2 ----------

async def get_news_doc(db: AsyncSession) -> dict[str, Any]:
    items = (
        await db.scalars(
            select(NewsItem).order_by(NewsItem.week_start.desc(), NewsItem.rank.asc())
        )
    ).all()
    return {
        "schema_version": "news.v2",
        "items": [
            {
                "id": n.news_key,
                "week_start": n.week_start.isoformat(),
                "rank": n.rank,
                "tags": n.tags,
                "title": n.title,
                "tldr": n.tldr,
                "source_name": n.source_name,
                "original_url": n.original_url,
                "source_published_at": n.source_published_at.isoformat(),
            }
            for n in items
        ],
    }


# ---------- 콘텐츠 인라인 편집 (F-CONTENT-001 §7) ----------

_EDITABLE_STATUSES = ("draft", "in_review")
_FLOW_LEAF_BLOCK_TYPES = {"text", "visual", "formula", "code"}
# collapse(접기 영역, §3.2 2026-07-28)는 leaf 블록을 담는 컨테이너 — 최상위에만 온다(깊이 1).
_FLOW_BLOCK_TYPES = _FLOW_LEAF_BLOCK_TYPES | {"collapse"}
# flow가 있는 섹션에 공존 금지(flow-레거시 배타, content-schema §8-13-1)
_FLOW_EXCLUSIVE_BODY_KEYS = ("body_md", "media")
_FLOW_EXCLUSIVE_SECTION_KEYS = ("summary", "code_illustration")

# --- 제한 스타일 스팬 게이트 (content-schema §3.2 / §8-16, 2026-07-07) --------------
# 학습자 산문 md 필드에 한해 디자인 토큰 enum 스팬만 허용. style=·<font>·원시 hex 반려.
_STYLE_SPAN_ENUM: dict[str, set[str]] = {
    "color": {"primary", "emphasis", "muted", "ink"},
    "size": {"small", "large"},
    "align": {"left", "center", "right"},
}
# 산문 md 필드 식별: key가 `_md`로 끝나거나 아래 집합. code.code·formula.katex·viz id·
# binds_cells 등은 이 규칙으로 자연히 제외된다(md가 아님).
_PROSE_MD_KEYS = frozenset({"note", "plain", "one_liner"})
# 실제 태그 형태(`<` 직후 태그명, 공백 없음)만 매칭 — 수식 `$x < span$`(공백)·`$a<b$`
# (span/font/p 아님) 오탐 방지. 속성 문자열은 그룹2로 분리 파싱.
_TAG_RE = re.compile(r"<(span|font|p)\b([^>]*)>", re.IGNORECASE)
_DATA_ATTR_RE = re.compile(r"data-([a-zA-Z0-9_-]+)\s*=\s*\"([^\"]*)\"")
_STYLE_ATTR_RE = re.compile(r"\bstyle\s*=", re.IGNORECASE)
_HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")


def _restricted_span_violations(text: str) -> list[str]:
    """산문 md 문자열의 제한 스타일 스팬 위반 사유 목록(§8-16). 빈=통과."""
    reasons: list[str] = []
    for m in _TAG_RE.finditer(text):
        tag = m.group(1).lower()
        attrs = m.group(2)
        whole = m.group(0)
        if tag == "font":  # ② <font> 금지
            reasons.append("<font> 태그 금지")
            continue
        if _STYLE_ATTR_RE.search(attrs):  # ① style= 속성 금지
            reasons.append(f"style= 속성 금지(<{tag}>)")
        if _HEX_RE.search(whole):  # ④ 태그 내 원시 hex 색상 리터럴 금지
            reasons.append("원시 hex 색상 리터럴 금지(디자인 토큰 enum만)")
        if tag == "span":  # ③ data-* 속성 화이트리스트
            for name, value in _DATA_ATTR_RE.findall(attrs):
                key = name.lower()
                if key not in _STYLE_SPAN_ENUM:
                    reasons.append(f"data-{name} 비허용 속성(color|size|align만)")
                elif value not in _STYLE_SPAN_ENUM[key]:
                    allowed = "|".join(sorted(_STYLE_SPAN_ENUM[key]))
                    reasons.append(f'data-{key}="{value}" 비허용 값({allowed})')
    return reasons


def _iter_prose_md(node: Any, path: str):
    """산문 md 문자열 필드만 (path, text) 재귀 yield — key가 `_md`로 끝나거나 note/
    plain/one_liner. code.code·katex·viz id 등 비-md 문자열은 키 규칙으로 자연 제외."""
    if isinstance(node, dict):
        for k, val in node.items():
            child = f"{path}.{k}" if path else k
            if isinstance(val, str):
                if k.endswith("_md") or k in _PROSE_MD_KEYS:
                    yield child, val
            else:
                yield from _iter_prose_md(val, child)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from _iter_prose_md(item, f"{path}[{i}]")


def _flow_block_violations(blk: Any, bloc: str, *, nested: bool) -> list[str]:
    """flow 블록 하나의 구조 단언(부패 방지). nested=True면 collapse 안의 자식이라
    다시 collapse일 수 없다(깊이 1 고정, content-schema §8-13-0)."""
    v: list[str] = []
    if not isinstance(blk, dict):
        return [f"{bloc}: 객체가 아님"]
    t = blk.get("type")
    allowed = _FLOW_LEAF_BLOCK_TYPES if nested else _FLOW_BLOCK_TYPES
    if t not in allowed:
        names = "|".join(sorted(allowed))
        suffix = "(접기 안에는 접기를 넣을 수 없음)" if nested else ""
        v.append(f"{bloc}.type: {names} 중 하나여야 함{suffix}")
        return v
    if t in ("text", "visual") and not blk.get("body_md"):
        v.append(f"{bloc}.body_md: 비어있지 않아야 함({t} 블록)")
    if t == "formula" and not isinstance(blk.get("katex"), str):
        v.append(f"{bloc}.katex: 문자열 필수(formula 블록)")
    if t == "code":
        if not isinstance(blk.get("code"), str):
            v.append(f"{bloc}.code: 문자열 필수(code 블록)")
        if not isinstance(blk.get("explanation_md"), str):
            v.append(f"{bloc}.explanation_md: 문자열 필수(code 블록)")
    if t == "visual" and not blk.get("viz"):
        v.append(f"{bloc}.viz: visual 블록에 viz 참조 필수")
    if t == "collapse":
        if not blk.get("title") or not isinstance(blk.get("title"), str):
            v.append(f"{bloc}.title: 문자열 title 필수(collapse 블록)")
        children = blk.get("blocks")
        if not isinstance(children, list) or not children:
            v.append(f"{bloc}.blocks: 1개 이상의 배열 필수(collapse 블록)")
        else:
            for c, child in enumerate(children):
                v.extend(_flow_block_violations(child, f"{bloc}.blocks[{c}]", nested=True))
        if "default_open" in blk and not isinstance(blk.get("default_open"), bool):
            v.append(f"{bloc}.default_open: 불리언이어야 함(collapse 블록)")
    return v


def validate_concept(concept: Any) -> list[str]:
    """서버 최소 구조 단언(api-spec §7.2) — 부패 방지만. 위반 목록 반환(빈=통과).

    품질 게이트(KaTeX 파싱·AST·viz index 실재·어체)는 발행 게이트 소유 — 여기서 안 함.
    """
    v: list[str] = []
    if not isinstance(concept, dict):
        return ["concept: 객체가 아님"]
    # 1. schema_version
    if concept.get("schema_version") != "concept.v1":
        v.append("schema_version: 'concept.v1'이어야 함")
    # 2. sections 비어있지 않은 배열
    sections = concept.get("sections")
    if not isinstance(sections, list) or not sections:
        v.append("sections: 비어있지 않은 배열이어야 함")
        return v
    seen_ids: set[str] = set()
    for i, s in enumerate(sections):
        loc = f"sections[{i}]"
        if not isinstance(s, dict):
            v.append(f"{loc}: 객체가 아님")
            continue
        sid = s.get("id")
        if not sid or not isinstance(sid, str):
            v.append(f"{loc}.id: 문자열 id 필수")
        else:
            loc = f"sections[{sid}]"
            if sid in seen_ids:
                v.append(f"{loc}.id: 문서 내 중복 id")
            seen_ids.add(sid)
        if not s.get("title") or not isinstance(s.get("title"), str):
            v.append(f"{loc}.title: 문자열 title 필수")

        body = s.get("body") if isinstance(s.get("body"), dict) else {}
        flow = body.get("flow")
        has_flow = isinstance(flow, list) and len(flow) > 0
        has_body_md = bool(body.get("body_md"))
        depth = s.get("depth") if isinstance(s.get("depth"), dict) else {}
        has_depth = bool(depth.get("easy")) and bool(depth.get("master"))
        # 3. 본문 존재
        if not (has_flow or has_body_md or has_depth):
            v.append(f"{loc}.body: flow/body_md/depth 중 하나로 본문이 있어야 함")
        # 4. flow-레거시 배타
        if has_flow:
            for k in _FLOW_EXCLUSIVE_BODY_KEYS:
                if body.get(k):
                    v.append(f"{loc}.body.{k}: flow와 공존 금지(flow-레거시 배타)")
            for k in _FLOW_EXCLUSIVE_SECTION_KEYS:
                if k in s and s.get(k):
                    v.append(f"{loc}.{k}: flow와 공존 금지(flow-레거시 배타)")
        # 5. flow 블록 형식(구조만) — collapse는 자식 blocks까지 1단 재귀
        if has_flow:
            for j, blk in enumerate(flow):
                v.extend(_flow_block_violations(blk, f"{loc}.flow[{j}]", nested=False))
        # 6. 제한 스타일 스팬 게이트(§8-16) — 산문 md 필드만 검사(code/katex/viz 제외)
        for fld, text in _iter_prose_md(s, loc):
            for reason in _restricted_span_violations(text):
                v.append(f"{fld}: {reason}")
    return v


def _concept_export_path(lesson: Lesson) -> Path:
    """git dual-write 대상: {content_dir}/{track}/{slug}/concept.json (env SSENBAI_CONTENT_DIR)."""
    track_key = lesson.lesson_id.split(".", 1)[0]
    return Path(get_settings().content_dir) / track_key / lesson.slug / "concept.json"


# --- 정준 키 순서 정규화 (D7 — git diff 최소화) ---------------------------------
# PostgreSQL JSONB는 키 순서를 정규화(길이→바이트순)하므로 GET→편집→PUT 왕복 후
# 요청 dict의 키 순서를 신뢰할 수 없다. export 전에 concept.v1 스키마 서술 순서
# (docs/content-schema.md §3/§3.1/§3.2)로 재귀 정렬해 결정론적 출력을 보장한다.
# 알 수 없는 키는 삭제하지 않고 정준 키들 뒤에 원래 상대 순서로 보존(전방호환).

_KEY_ORDER: dict[str, tuple[str, ...]] = {
    "root": ("schema_version", "sections"),
    "section": ("id", "title", "summary", "code_illustration", "body", "depth", "binds_cells"),
    "body": ("body_md", "katex", "media", "citations", "flow"),
    "flow.text": ("type", "body_md"),
    "flow.visual": ("type", "viz", "caption", "body_md"),
    "flow.formula": ("type", "katex", "label", "vars", "note", "plain", "point"),
    "flow.code": ("type", "language", "framework", "code", "explanation_md", "static_output"),
    "flow.collapse": ("type", "title", "default_open", "blocks"),
    "sym": ("sym", "meaning"),
    "summary": ("one_liner", "formulas", "cautions", "symbols", "media", "narrative"),
    "formula_item": ("label", "katex", "vars", "note", "plain", "point"),
    "narrative": ("what_md", "what_formulas", "why_md", "when_md", "how_md", "recap_md"),
    "depth": ("easy", "master"),
    "depth_body": ("body_md", "katex", "citations", "media"),
    "code_illustration": ("language", "framework", "code", "explanation_md", "static_output"),
}
# 컨텍스트별 자식 키 → 자식 컨텍스트(값이 list면 각 원소에 적용)
_CHILD_CTX: dict[str, dict[str, str]] = {
    "root": {"sections": "section"},
    "section": {
        "summary": "summary",
        "code_illustration": "code_illustration",
        "body": "body",
        "depth": "depth",
    },
    "body": {"flow": "flow"},
    "flow.formula": {"vars": "sym"},
    "flow.collapse": {"blocks": "flow"},  # 자식도 블록 정준 순서로(깊이 1)
    "summary": {"formulas": "formula_item", "symbols": "sym", "narrative": "narrative"},
    "formula_item": {"vars": "sym"},
    "narrative": {"what_formulas": "formula_item"},
    "depth": {"easy": "depth_body", "master": "depth_body"},
}


def _norm_order(node: Any, ctx: str) -> Any:
    if isinstance(node, list):
        return [_norm_order(x, ctx) for x in node]
    if not isinstance(node, dict):
        return node
    if ctx == "flow":  # 블록은 type별 정준 순서로 디스패치
        block_ctx = f"flow.{node.get('type')}"
        if block_ctx not in _KEY_ORDER:
            return dict(node)  # 알 수 없는 블록 type — 원래 순서 보존
        ctx = block_ctx
    order = _KEY_ORDER[ctx]
    children = _CHILD_CTX.get(ctx, {})
    out: dict[str, Any] = {}
    for k in order:  # 정준 키(존재하는 것만) 우선
        if k in node:
            out[k] = _norm_order(node[k], children[k]) if k in children else node[k]
    for k, v in node.items():  # 알 수 없는 키 — 원래 상대 순서로 뒤에 보존
        if k not in out:
            out[k] = _norm_order(v, children[k]) if k in children else v
    return out


def normalize_concept_key_order(concept: Any) -> Any:
    """concept.v1 문서를 스키마 정준 키 순서로 재귀 정렬(멱등·의미 무변경)."""
    if not isinstance(concept, dict):
        return concept
    return _norm_order(concept, "root")


def _serialize_concept(concept: Any) -> str:
    """seed 왕복 규약(2-스페이스·ensure_ascii=false·末尾 개행) + 정준 키 순서."""
    return json.dumps(normalize_concept_key_order(concept), ensure_ascii=False, indent=2) + "\n"


def _export_concept_file(lesson: Lesson, concept: Any) -> Path:
    """concept.json 원자적 재작성(temp write → os.replace). 실패 시 예외 전파."""
    path = _concept_export_path(lesson)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".concept-", suffix=".json.tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(_serialize_concept(concept))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


def _parse_instant(raw: str) -> datetime | None:
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


async def edit_concept(
    db: AsyncSession,
    lesson_key: str,
    user: User,
    concept: Any,
    expected_updated_at: str | None,
) -> dict[str, Any]:
    """PUT /lessons/{lesson_key}/concept — 전체 문서 교체 + git dual-write + 감사.

    권한(content.edit)은 라우터 가드에서 이미 검사됨. 여기선 가시성·상태·잠금·검증·저장.
    """
    lesson = await get_visible_lesson(db, lesson_key, user)  # 404 LESSON_NOT_FOUND

    # 상태 가드 — draft/in_review만 편집 가능(published/approved는 발행 경계 소유)
    if lesson.status not in _EDITABLE_STATUSES:
        raise ApiError(
            409,
            "EDIT_FORBIDDEN_STATUS",
            f"'{lesson.status}' 상태는 인라인 편집할 수 없습니다(draft/in_review만).",
            detail={"status": lesson.status},
        )

    # 낙관적 잠금(advisory) — expected_updated_at 제공 시에만 검사
    if expected_updated_at is not None:
        current_iso = lesson.updated_at.isoformat() if lesson.updated_at else None
        expected_dt = _parse_instant(expected_updated_at)
        if expected_dt is None or lesson.updated_at is None or expected_dt != lesson.updated_at:
            raise ApiError(
                409,
                "EDIT_CONFLICT",
                "다른 세션이 먼저 저장했습니다. 최신본을 다시 불러온 뒤 재시도하세요.",
                detail={"updated_at": current_iso},
            )

    # 최소 구조 검증(부패 방지)
    violations = validate_concept(concept)
    if violations:
        raise ApiError(
            422,
            "CONCEPT_INVALID",
            "개념 문서 구조 검증에 실패했습니다.",
            detail={"violations": violations},
        )

    # 정준 키 순서 정규화(D7) — JSONB 왕복으로 뒤섞인 요청 키 순서를 스키마 서술
    # 순서로 복원. DB·git export·응답 에코 모두 이 정규화본을 사용한다.
    concept = normalize_concept_key_order(concept)

    # 저장(DB) — updated_at은 낙관적 잠금 토큰이므로 명시적으로 now 지정
    now = datetime.now(timezone.utc)
    lesson.concept = concept
    lesson.updated_by = user.id
    lesson.updated_at = now
    await db.flush()

    # git dual-write — 실패 시 DB 롤백 + 507(저장 원자성)
    try:
        _export_concept_file(lesson, concept)
    except Exception as e:  # noqa: BLE001
        await db.rollback()
        raise ApiError(
            507,
            "CONTENT_EXPORT_FAILED",
            "콘텐츠 파일 내보내기에 실패해 저장을 취소했습니다.",
            detail={"reason": str(e)},
        ) from e

    # 감사(content-pipeline 상태머신과 별개 — 인플레이스 편집 추적)
    db.add(
        AuditLog(
            actor_id=user.id,
            action="content_edited",
            resource=f"lesson:{lesson.lesson_id}",
            detail={"content_version": lesson.content_version},
        )
    )
    await db.commit()

    return {
        "lesson_id": lesson.lesson_id,
        "status": lesson.status,
        "content_version": lesson.content_version,
        "updated_at": now.isoformat(),
        "concept": concept,
    }


# ---------- 노트북 인라인 편집 (F-CONTENT-001 슬라이스4) ----------
#
# 계약: _workspace/contracts/notebook-inline-edit.md
# 편집 가능: markdown `source` · code `learning_objective` · variant `hints[]` +
# markdown 셀의 추가·삭제·이동. 그 외는 전부 잠금이며 변경 시 422로 **하드 반려**한다(D-E).

_CELL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
_CELL_TYPES = ("code", "markdown")
# 변형 수준 잠금 필드(§3.2) — hints만 편집 가능
_LOCKED_VARIANT_FIELDS = (
    "full_solution",
    "slots",
    "block_split",
    "distractors",
    "static_output",
    # typed 출력은 이미지 경로·표 데이터를 담는 저작 자산이다. 잠금하지 않으면 인라인
    # 편집기가 무가드로 덮어쓸 수 있다(계약 notebook-cell-outputs.md §6.1 주의).
    "outputs",
    "reveal_on_complete",
)


# --- 렌더러 계약 이식 (frontend/src/lib/cell.ts · CodeSkeleton.tsx) ---------------
# 이 3개 함수는 **프론트가 정본**이다. 드리프트하면 프론트에서 정상 렌더되는 셀이
# 저장에서 반려되거나(그 반대) 하므로, QA §8.4가 픽스처 전량 교차검증으로 감시한다.


def _is_whole_cell(variant: dict[str, Any]) -> bool:
    """cell.ts `isWholeCell` 이식 — 단일 슬롯의 답이 full_solution 전체면 whole(hard) 모드."""
    slots = variant.get("slots")
    full = variant.get("full_solution")
    if not isinstance(slots, list) or len(slots) != 1 or not isinstance(full, str):
        return False
    first = slots[0]
    return (
        isinstance(first, dict)
        and isinstance(first.get("answer"), str)
        and first["answer"].strip() == full.strip()
    )


def _sequential_anchor_failure(full: str, needles: list[str]) -> int | None:
    """`CodeSkeleton.buildSegments`의 `full.indexOf(x, cursor)` 순차 탐색 이식.

    모든 needle이 순서대로·비중첩으로 발견되면 None, 아니면 실패한 인덱스를 반환한다.
    (TS 원본은 `at === -1`에서 조용히 빈칸을 엉뚱한 위치에 붙인다 — 그 조건이 곧 부패다.)
    """
    cursor = 0
    for i, needle in enumerate(needles):
        if not isinstance(needle, str):
            return i
        at = full.find(needle, cursor)
        if at == -1:
            return i
        cursor = at + len(needle)
    return None


# --- typed 셀 출력(V17~V24) — 계약 _workspace/contracts/notebook-cell-outputs.md §6.1 ------
#
# **계층 A(API)는 구조만 본다.** 파일시스템을 만지지 않는다 — 개발자 워킹트리에 이미지
# 바이너리가 없다는 이유로 편집 API가 422를 뱉으면 안 된다(계약 D9). 자산 실재·선언
# 크기 일치·재현 소스 실재는 계층 B(발행 게이트 단언 8-1)의 몫이다.

_OUTPUT_TYPES = ("stream", "table", "image", "error")
# 레슨 outputs/ 기준 상대 경로 — 절대 경로·상위 참조 금지(§4 경로 안전)
_OUTPUT_PATH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
_IMAGE_EXTS = (".webp", ".png")
_TABLE_CELL_TYPES = (str, int, float, bool)


def _is_pos_int(x: Any) -> bool:
    """양의 정수(bool 제외 — 파이썬에서 True는 int의 인스턴스다)."""
    return isinstance(x, int) and not isinstance(x, bool) and x > 0


def _is_nonneg_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def _validate_output_path(value: Any, loc: str, exts: tuple[str, ...]) -> list[str]:
    v: list[str] = []
    if not isinstance(value, str) or not value:
        v.append(f"{loc}: 비어있지 않은 문자열 필수")
        return v
    if not _OUTPUT_PATH_RE.match(value) or ".." in value:
        v.append(f"{loc}: 상대 경로 형식 위반(상위 경로 참조 금지)")
    elif not value.endswith(exts):
        v.append(f"{loc}: 확장자는 {'|'.join(exts)} 중 하나여야 함")
    return v


def _validate_outputs(outputs: Any, loc: str) -> list[str]:
    """V17~V23 — typed 출력 목록의 구조 단언(파일시스템 접근 없음)."""
    v: list[str] = []
    # V17
    if not isinstance(outputs, list) or not outputs:
        return [f"{loc}: 비어있지 않은 배열이어야 함(출력 없는 셀은 필드 자체를 생략)"]

    for i, item in enumerate(outputs):
        iloc = f"{loc}[{i}]"
        # V18
        if not isinstance(item, dict):
            v.append(f"{iloc}: 객체가 아님")
            continue
        otype = item.get("type")
        if otype not in _OUTPUT_TYPES:
            v.append(f"{iloc}.type: {'|'.join(_OUTPUT_TYPES)} 중 하나여야 함")
            continue

        if otype in ("stream", "error"):
            # V19
            text_ = item.get("text")
            if not isinstance(text_, str) or not text_:
                v.append(f"{iloc}.text: 비어있지 않은 문자열 필수")
            if otype == "error":
                for k in ("ename", "evalue"):
                    if k in item and not isinstance(item[k], str):
                        v.append(f"{iloc}.{k}: 문자열이어야 함")

        elif otype == "table":
            # V20 — columns/rows + 직사각 + 셀 값 원시형
            columns = item.get("columns")
            if (
                not isinstance(columns, list)
                or not columns
                or not all(isinstance(c, str) for c in columns)
            ):
                v.append(f"{iloc}.columns: 1개 이상의 문자열 배열 필수")
                columns = None
            rows = item.get("rows")
            if not isinstance(rows, list):
                v.append(f"{iloc}.rows: 배열 필수")
                rows = None
            if rows is not None:
                for r, row in enumerate(rows):
                    if not isinstance(row, list):
                        v.append(f"{iloc}.rows[{r}]: 배열이어야 함")
                        continue
                    if columns is not None and len(row) != len(columns):
                        v.append(
                            f"{iloc}.rows[{r}]: 열 수 불일치"
                            f"({len(row)} != {len(columns)})"
                        )
                    for c, cellv in enumerate(row):
                        if cellv is not None and not isinstance(cellv, _TABLE_CELL_TYPES):
                            v.append(
                                f"{iloc}.rows[{r}][{c}]: "
                                f"string|number|boolean|null만 허용(중첩 구조 금지)"
                            )
            # V21 — 선택 필드. **값이 없으면 키를 생략한다(null 금지)** — 원소 내부의
            # 선택 필드는 `키 생략 == 값 없음`이 FE·엔진 공통 확정이라 명시 null을 반려한다.
            # (변형 수준 `outputs: null`은 distractors/hints 선례대로 부재와 동일 취급.)
            if "index" in item:
                index = item["index"]
                if not isinstance(index, list) or not all(isinstance(x, str) for x in index):
                    v.append(f"{iloc}.index: 문자열 배열이어야 함")
                elif rows is not None and len(index) != len(rows):
                    v.append(f"{iloc}.index: rows와 길이가 같아야 함")
            if "dtypes" in item:
                dtypes = item["dtypes"]
                if not isinstance(dtypes, list) or not all(isinstance(x, str) for x in dtypes):
                    v.append(f"{iloc}.dtypes: 문자열 배열이어야 함")
                elif columns is not None and len(dtypes) != len(columns):
                    v.append(f"{iloc}.dtypes: columns와 길이가 같아야 함")
            if "caption" in item and not isinstance(item["caption"], str):
                v.append(f"{iloc}.caption: 문자열이어야 함")
            if "truncated" in item:
                truncated = item["truncated"]
                if not isinstance(truncated, dict):
                    v.append(f"{iloc}.truncated: 객체여야 함")
                else:
                    if not _is_nonneg_int(truncated.get("rows_total")):
                        v.append(f"{iloc}.truncated.rows_total: 음이 아닌 정수 필수")
                    if "cols_total" in truncated and not _is_nonneg_int(
                        truncated["cols_total"]
                    ):
                        v.append(f"{iloc}.truncated.cols_total: 음이 아닌 정수여야 함")

        else:  # image
            # V22 — 경로 형식·확장자(실재 여부는 발행 게이트 8-1 소관)
            v += _validate_output_path(item.get("src"), f"{iloc}.src", _IMAGE_EXTS)
            v += _validate_output_path(item.get("source"), f"{iloc}.source", (".py",))
            # V23 — 접근성·레이아웃 박스
            alt = item.get("alt")
            if not isinstance(alt, str) or not alt.strip():
                v.append(f"{iloc}.alt: 비어있지 않은 문자열 필수(접근성)")
            for k in ("width", "height"):
                if not _is_pos_int(item.get(k)):
                    v.append(f"{iloc}.{k}: 양의 정수 필수")
            if "caption" in item and not isinstance(item["caption"], str):
                v.append(f"{iloc}.caption: 문자열이어야 함")
    return v


def _validate_variant(variant: Any, loc: str, difficulty: str) -> list[str]:
    """변형 1개의 렌더러 불변식 검사(V10~V14). 정상 경로에서는 §3.2 잠금 가드가 먼저 걸러낸다."""
    v: list[str] = []
    if not isinstance(variant, dict):
        return [f"{loc}: 객체가 아님"]

    full = variant.get("full_solution")
    if not isinstance(full, str) or not full:
        v.append(f"{loc}.full_solution: 비어있지 않은 문자열 필수")
    if not isinstance(variant.get("static_output"), str):
        v.append(f"{loc}.static_output: 문자열 필수")
    if not isinstance(variant.get("reveal_on_complete"), bool):
        v.append(f"{loc}.reveal_on_complete: 불리언 필수")

    slots = variant.get("slots")
    if not isinstance(slots, list) or not slots:
        v.append(f"{loc}.slots: 비어있지 않은 배열 필수")
        slots = []
    answers: list[str] = []
    for i, s in enumerate(slots):
        if not isinstance(s, dict) or not isinstance(s.get("id"), str) or not s.get("id"):
            v.append(f"{loc}.slots[{i}].id: 문자열 id 필수")
        if not isinstance(s.get("answer"), str) or not s.get("answer"):
            v.append(f"{loc}.slots[{i}].answer: 비어있지 않은 문자열 필수")
        else:
            answers.append(s["answer"])

    split = variant.get("block_split")
    blocks = split.get("blocks") if isinstance(split, dict) else None
    if not isinstance(blocks, list) or not blocks:
        v.append(f"{loc}.block_split.blocks: 비어있지 않은 배열 필수")
        blocks = []
    elif not all(isinstance(b, str) and b for b in blocks):
        v.append(f"{loc}.block_split.blocks: 원소는 비어있지 않은 문자열이어야 함")
        blocks = []

    # V8 — hints는 표시 전용이지만 문자열로 렌더되므로 형식은 단언한다
    hints = variant.get("hints")
    if hints is not None:
        if not isinstance(hints, list) or not all(
            isinstance(h, str) and h.strip() for h in hints
        ):
            v.append(f"{loc}.hints: 비어있지 않은 문자열 배열이어야 함")

    # V14 — distractors: medium 전용 + 정답 블록과 동수 + 정답과 비겹침
    distractors = variant.get("distractors")
    if distractors is not None:
        if difficulty != "medium":
            v.append(f"{loc}.distractors: medium 변형에만 존재할 수 있음(현재 {difficulty})")
        if not isinstance(distractors, list) or not all(
            isinstance(d, str) and d for d in distractors
        ):
            v.append(f"{loc}.distractors: 비어있지 않은 문자열 배열이어야 함")
        elif blocks:
            if len(distractors) != len(blocks):
                v.append(
                    f"{loc}.distractors: 정답 블록과 동수여야 함"
                    f"({len(distractors)} != {len(blocks)})"
                )
            if set(distractors) & set(blocks):
                v.append(f"{loc}.distractors: 정답 블록과 겹칠 수 없음")

    # V17~V23 — typed 출력(선택). 부재면 레거시 경로이며 단언 대상이 아니다.
    # V24는 별도 코드가 아니다: 위 `static_output: 문자열 필수` 단언이 outputs 유무와
    # 무관하게 그대로 걸린다(완화 금지 — 계약 §2.1·§6.1).
    if variant.get("outputs") is not None:
        v += _validate_outputs(variant["outputs"], f"{loc}.outputs")

    if v or not isinstance(full, str):
        return v  # 형식이 깨진 상태에서 앵커 계약을 검사하면 무의미한 위반이 쏟아진다

    if _is_whole_cell(variant):
        # V11 — whole 모드 정의 재단언(슬롯 1개 + 답 == full)
        # V13 — blocks가 full_solution을 순서대로·비중첩 커버
        fail = _sequential_anchor_failure(full, blocks)
        if fail is not None:
            v.append(
                f"{loc}.block_split.blocks[{fail}]: whole 모드에서 full_solution을 "
                f"순서대로·비중첩 커버하지 못함(팔레트 재구성 불가)"
            )
    else:
        # V10 — inline 모드에서 팔레트는 슬롯 정답과 순서까지 동일해야 한다
        if blocks and blocks != answers:
            v.append(
                f"{loc}.block_split.blocks: inline 모드에서는 slots[].answer와 "
                f"순서까지 동일해야 함"
            )
        # V12 — 슬롯 앵커 순차 탐색(CodeSkeleton.buildSegments)
        fail = _sequential_anchor_failure(full, answers)
        if fail is not None:
            v.append(
                f"{loc}.slots[{fail}]: full_solution에서 앵커를 찾지 못함"
                f"(코드 등장 순서와 불일치 — 빈칸이 엉뚱한 위치에 렌더됨)"
            )
    return v


def validate_notebook(notebook: Any) -> list[str]:
    """서버 최소 구조 단언(계약 §3.1). 위반 목록 반환(빈=통과).

    `validate_concept`과 동일 철학이나 "부패"의 정의가 넓다 — 렌더러가 조용히
    오작동하는 조건(앵커 유실·블록 불일치)이 전부 부패다.
    """
    v: list[str] = []
    if not isinstance(notebook, dict):
        return ["notebook: 객체가 아님"]
    # V1
    if notebook.get("schema_version") != "notebook.v1":
        v.append("schema_version: 'notebook.v1'이어야 함")
    # V2
    cells = notebook.get("cells")
    if not isinstance(cells, list) or not cells:
        v.append("cells: 비어있지 않은 배열이어야 함")
        return v

    seen: set[str] = set()
    for i, cell in enumerate(cells):
        loc = f"cells[{i}]"
        if not isinstance(cell, dict):
            v.append(f"{loc}: 객체가 아님")
            continue
        # V3
        cid = cell.get("id")
        if not isinstance(cid, str) or not _CELL_ID_RE.match(cid):
            v.append(f"{loc}.id: ^[A-Za-z0-9][A-Za-z0-9._-]{{0,79}}$ 형식의 id 필수")
        else:
            loc = f"cells[{cid}]"
            if cid in seen:
                v.append(f"{loc}.id: 문서 내 중복 id")
            seen.add(cid)
        # V4
        ctype = cell.get("type")
        if ctype not in _CELL_TYPES:
            v.append(f"{loc}.type: code|markdown 중 하나여야 함")
            continue

        if ctype == "markdown":
            source = cell.get("source")
            # V5
            if not isinstance(source, str) or not source.strip():
                v.append(f"{loc}.source: 비어있지 않은 문자열 필수")
                continue
            # V9 — 산문 md 제한 스타일 스팬 게이트(개념과 같은 sanitize 표면)
            for reason in _restricted_span_violations(source):
                v.append(f"{loc}.source: {reason}")
            continue

        # V6
        if not isinstance(cell.get("learning_objective"), str) or not cell[
            "learning_objective"
        ].strip():
            v.append(f"{loc}.learning_objective: 비어있지 않은 문자열 필수")
        if "intentional_error" in cell and not isinstance(cell["intentional_error"], bool):
            v.append(f"{loc}.intentional_error: 불리언이어야 함")
        # V7
        impls = cell.get("implementations")
        if not isinstance(impls, list) or not impls:
            v.append(f"{loc}.implementations: 길이 1 이상의 배열 필수")
            impls = []
        archived = cell.get("archived_implementations")
        if archived is not None and not isinstance(archived, list):
            v.append(f"{loc}.archived_implementations: 배열이어야 함")
            archived = []

        for is_archived, group in ((False, impls), (True, archived or [])):
            key = "archived_implementations" if is_archived else "implementations"
            for j, impl in enumerate(group):
                iloc = f"{loc}.{key}[{j}]"
                if not isinstance(impl, dict):
                    v.append(f"{iloc}: 객체가 아님")
                    continue
                # V15 — enum + 보존 전용 스택 게이트(archived[]에만 허용)
                stack = impl.get("stack")
                if stack not in STACKS:
                    v.append(f"{iloc}.stack: 미등록 stack {stack!r}")
                elif not is_archived and stack in PRESERVED_ONLY_STACKS:
                    v.append(
                        f"{iloc}.stack: {stack!r}는 보존 전용 — "
                        f"archived_implementations[]에만 올 수 있음"
                    )
                role = impl.get("role")
                if role not in IMPLEMENTATION_ROLES:
                    v.append(f"{iloc}.role: practice|scratch 중 하나여야 함")
                variants = impl.get("variants")
                if not isinstance(variants, dict) or not variants:
                    v.append(f"{iloc}.variants: 비어있지 않은 객체 필수")
                    continue
                for diff, variant in variants.items():
                    if diff not in DIFFICULTY_ORDER:
                        v.append(f"{iloc}.variants.{diff}: easy|medium|hard 중 하나여야 함")
                        continue
                    v += _validate_variant(variant, f"{iloc}.variants.{diff}", diff)
                # V16은 경고(반려 아님) — §4.2가 hard 생략을 운영상 허용하므로 저장을 막지 않는다.
    return v


def notebook_locked_changes(stored: dict[str, Any], submitted: dict[str, Any]) -> list[dict]:
    """§3.2 잠금 필드 diff 가드 — 변경된 잠금 경로 목록(빈=통과).

    Python dict 구조 비교라 키 순서에 영향받지 않는다(개념 D7의 정규화 문제가 여기선
    비교 방식 선택만으로 해소된다 — 계약 §3.2/§4.3).
    """
    changes: list[dict[str, Any]] = []

    def add(path: str, was: Any, now: Any) -> None:
        changes.append({"path": path, "stored": was, "submitted": now})

    if stored.get("schema_version") != submitted.get("schema_version"):
        add("schema_version", stored.get("schema_version"), submitted.get("schema_version"))

    s_cells = [c for c in (stored.get("cells") or []) if isinstance(c, dict)]
    r_cells = [c for c in (submitted.get("cells") or []) if isinstance(c, dict)]

    # 코드 셀의 집합·상대 순서는 불변(흐름형 노트북의 상태 승계 전제)
    s_code = [c.get("id") for c in s_cells if c.get("type") == "code"]
    r_code = [c.get("id") for c in r_cells if c.get("type") == "code"]
    if s_code != r_code:
        add("cells[].code_cell_order", s_code, r_code)
        return changes  # 코드 셀 대응이 깨지면 이하 비교는 무의미한 노이즈다

    s_by_id = {c.get("id"): c for c in s_cells}
    for r in r_cells:
        cid = r.get("id")
        s = s_by_id.get(cid)
        if s is None:  # 신규 셀 — markdown 추가만 허용(code 신규는 위 순서 비교가 이미 차단)
            if r.get("type") != "markdown":
                add(f"cells[{cid}].type", None, r.get("type"))
            continue
        if s.get("type") != r.get("type"):
            add(f"cells[{cid}].type", s.get("type"), r.get("type"))
            continue
        if s.get("type") != "code":
            continue

        base = f"cells[{cid}]"
        if bool(s.get("intentional_error", False)) != bool(r.get("intentional_error", False)):
            add(f"{base}.intentional_error", s.get("intentional_error"), r.get("intentional_error"))
        if s.get("archived_implementations") != r.get("archived_implementations"):
            add(
                f"{base}.archived_implementations",
                s.get("archived_implementations"),
                r.get("archived_implementations"),
            )

        s_impls = s.get("implementations") or []
        r_impls = r.get("implementations") or []
        if len(s_impls) != len(r_impls):
            add(f"{base}.implementations", len(s_impls), len(r_impls))
            continue
        for i, (si, ri) in enumerate(zip(s_impls, r_impls)):
            iloc = f"{base}.implementations[{i}]"  # 인덱스 = 탭 표시 순서(잠금)
            if not isinstance(ri, dict):
                add(iloc, si, ri)
                continue
            for k in ("stack", "role"):
                if si.get(k) != ri.get(k):
                    add(f"{iloc}.{k}", si.get(k), ri.get(k))
            sv = si.get("variants") or {}
            rv = ri.get("variants") if isinstance(ri.get("variants"), dict) else {}
            if set(sv) != set(rv):
                add(f"{iloc}.variants", sorted(sv), sorted(rv))
                continue
            for diff in sv:
                s_var, r_var = sv[diff], rv[diff]
                if not isinstance(r_var, dict):
                    add(f"{iloc}.variants.{diff}", s_var, r_var)
                    continue
                for f in _LOCKED_VARIANT_FIELDS:
                    # 키 생략과 null 명시는 동일 취급(§2.2 — variant_to_dict가 None이면 키 생략)
                    if s_var.get(f) != r_var.get(f):
                        add(f"{iloc}.variants.{diff}.{f}", s_var.get(f), r_var.get(f))
    return changes


def notebook_binds_violations(concept: Any, removed_cell_ids: set[str]) -> list[str]:
    """D-6 — 삭제되는 셀을 개념 섹션 `binds_cells`가 참조 중이면 위반(교차 불변식)."""
    v: list[str] = []
    if not removed_cell_ids or not isinstance(concept, dict):
        return v
    for section in concept.get("sections") or []:
        if not isinstance(section, dict):
            continue
        sid = section.get("id")
        for bound in section.get("binds_cells") or []:
            if bound in removed_cell_ids:
                v.append(
                    f"cells[{bound}]: 개념 섹션 {sid}.binds_cells가 참조 중 — "
                    f"먼저 개념에서 참조를 제거하세요"
                )
    return v


def _notebook_export_path(lesson: Lesson) -> Path:
    """git dual-write 대상: {content_dir}/{track}/{slug}/notebook.json (§5.1)."""
    track_key = lesson.lesson_id.split(".", 1)[0]
    return Path(get_settings().content_dir) / track_key / lesson.slug / "notebook.json"


def _serialize_notebook(doc: Any) -> str:
    """seed 왕복 규약(2-스페이스·ensure_ascii=False·末尾 개행). 정준 키 순서는
    `get_notebook_doc`의 조립 순서가 이미 보장하므로 별도 정규화 함수를 두지 않는다(§4.3)."""
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def _export_notebook_file(lesson: Lesson, doc: Any) -> Path:
    """notebook.json 원자적 재작성(temp write → os.replace). 실패 시 예외 전파."""
    path = _notebook_export_path(lesson)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".notebook-", suffix=".json.tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(_serialize_notebook(doc))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


async def edit_notebook(
    db: AsyncSession,
    lesson_key: str,
    user: User,
    notebook_doc: Any,
    expected_updated_at: str | None,
) -> dict[str, Any]:
    """PUT /lessons/{lesson_key}/notebook — 전체 문서 교체 + git dual-write + 감사.

    쓰기 순서는 계약 §4.1 그대로. **`lessons` 행은 어느 단계에서도 쓰지 않는다**(D-B) —
    `TimestampMixin.onupdate` 때문에 건드리기만 해도 개념 편집 토큰이 밀린다.
    """
    lesson = await get_visible_lesson(db, lesson_key, user)  # 404 LESSON_NOT_FOUND

    # 2. 상태 가드
    if lesson.status not in _EDITABLE_STATUSES:
        raise ApiError(
            409,
            "EDIT_FORBIDDEN_STATUS",
            f"'{lesson.status}' 상태는 인라인 편집할 수 없습니다(draft/in_review만).",
            detail={"status": lesson.status},
        )

    # 3. notebook 행 — 신규 생성은 슬라이스4 범위 밖(§7)
    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    if notebook is None:
        raise ApiError(404, "NOTEBOOK_NOT_FOUND", f"노트북이 없습니다: {lesson.lesson_id}")

    # 4. 낙관적 잠금(advisory) — 토큰 소스는 notebooks.updated_at (D-A)
    if expected_updated_at is not None:
        current_iso = notebook.updated_at.isoformat() if notebook.updated_at else None
        expected_dt = _parse_instant(expected_updated_at)
        if (
            expected_dt is None
            or notebook.updated_at is None
            or expected_dt != notebook.updated_at
        ):
            raise ApiError(
                409,
                "EDIT_CONFLICT",
                "다른 세션이 먼저 저장했습니다. 최신본을 다시 불러온 뒤 재시도하세요.",
                detail={"updated_at": current_iso},
            )

    # 5. 구조 검증
    violations = validate_notebook(notebook_doc)
    if violations:
        raise ApiError(
            422,
            "NOTEBOOK_INVALID",
            "노트북 문서 구조 검증에 실패했습니다.",
            detail={"violations": violations},
        )

    # 6. 잠금 필드 diff 가드 + binds_cells 교차 가드
    stored = await get_notebook_doc(db, lesson, viewer=None)
    changes = notebook_locked_changes(stored, notebook_doc)
    if changes:
        raise ApiError(
            422,
            "NOTEBOOK_LOCKED_FIELD_MODIFIED",
            "편집할 수 없는 영역이 변경된 상태로 전송되었습니다.",
            detail={"changes": changes},
        )
    removed = {c["id"] for c in stored["cells"]} - {c["id"] for c in notebook_doc["cells"]}
    binds = notebook_binds_violations(lesson.concept, removed)
    if binds:
        raise ApiError(
            422, "NOTEBOOK_INVALID", "노트북 문서 구조 검증에 실패했습니다.",
            detail={"violations": binds},
        )

    # 7~8. 셀·변형 저장(공용 writer) + 토큰 명시 전진(D-C)
    track_key = lesson.lesson_id.split(".", 1)[0]
    await write_notebook_cells(
        db, notebook, track=track_key, slug=lesson.slug, cells=notebook_doc["cells"]
    )
    now = datetime.now(timezone.utc)
    # 셀만 바뀌면 notebooks 행은 UPDATE되지 않아 onupdate가 발화하지 않는다 → 토큰이
    # 전진하지 않아 낙관적 잠금이 조용히 무력화된다. 명시 지정이 필수(D-C).
    notebook.updated_at = now
    notebook.updated_by = user.id
    await db.flush()

    # 10. 재조립 — 응답·git 파일·다음 GET이 전부 이 함수의 출력이라 삼자가 정의상 일치(§4.3)
    doc = await get_notebook_doc(db, lesson, viewer=None)

    # 11. git dual-write — 실패 시 DB 롤백 + 507(파일이 내구 소스, DB는 서빙 캐시)
    try:
        _export_notebook_file(lesson, doc)
    except Exception as e:  # noqa: BLE001
        await db.rollback()
        raise ApiError(
            507,
            "CONTENT_EXPORT_FAILED",
            "콘텐츠 파일 내보내기에 실패해 저장을 취소했습니다.",
            detail={"reason": str(e)},
        ) from e

    # 12. 감사 — 개념의 content_edited와 구분(§7)
    db.add(
        AuditLog(
            actor_id=user.id,
            action="notebook_edited",
            resource=f"lesson:{lesson.lesson_id}",
            detail={"content_version": lesson.content_version},
        )
    )
    await db.commit()

    return {
        "lesson_id": lesson.lesson_id,
        "status": lesson.status,  # 편집으로 불변(발행 경계 소유)
        "content_version": lesson.content_version,  # 미증분
        "updated_at": now.isoformat(),  # 다음 저장의 expected_updated_at
        "notebook": doc,
    }


# --- 코드 미니 사전 오버라이드 (2026-07-09) --------------------------------------

_DICT_KEY_RE = re.compile(r"^(entry|param):[A-Za-z_][\w.]{0,150}$")
_DICT_DOC_MAX_BYTES = 20_000
# 오버라이드 가능한 텍스트 필드(정체성 필드 key/kind/library는 편집 불가)
_DICT_ENTRY_FIELDS = {
    "displayName", "summary", "signature", "returns", "example", "caution",
    "officialDocsUrl", "parameters",
    # 라이브러리/모듈 항목(2026-08-04) — "왜 불러오는가" 편집분
    "purpose", "typicalUses", "importForms",
}
_DICT_PARAM_FIELDS = {"displayName", "summary", "commonMeaning", "examples", "caution"}


def _dict_overrides_path() -> Path:
    """git dual-write 대상: {content_dir}/code-dictionary-overrides.json."""
    return Path(get_settings().content_dir) / "code-dictionary-overrides.json"


def _validate_dict_doc(key: str, doc: Any) -> list[str]:
    v: list[str] = []
    if not isinstance(doc, dict):
        return ["doc: 객체여야 합니다"]
    if len(json.dumps(doc, ensure_ascii=False)) > _DICT_DOC_MAX_BYTES:
        v.append("doc: 20KB를 초과합니다")
    allowed = _DICT_ENTRY_FIELDS if key.startswith("entry:") else _DICT_PARAM_FIELDS
    for k, val in doc.items():
        if k not in allowed:
            v.append(f"doc.{k}: 편집할 수 없는 필드입니다")
        elif k == "parameters":
            if not isinstance(val, list) or not all(
                isinstance(x, dict)
                and isinstance(x.get("name"), str)
                and isinstance(x.get("meaning"), str)
                for x in val
            ):
                v.append("doc.parameters: [{name, meaning}] 목록이어야 합니다")
        elif k in {"examples", "typicalUses", "importForms"}:
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                v.append(f"doc.{k}: 문자열 목록이어야 합니다")
        elif not isinstance(val, str):
            v.append(f"doc.{k}: 문자열이어야 합니다")
    return v


async def get_code_dictionary_doc(db: AsyncSession) -> dict[str, Any]:
    """GET /code-dictionary — 전체 오버라이드 맵(공개 읽기)."""
    rows = (await db.execute(select(CodeDictionaryOverride))).scalars().all()
    return {"schema_version": "code-dictionary.v1", "entries": {r.dict_key: r.doc for r in rows}}


def _export_dict_overrides_file(entries: dict[str, Any]) -> Path:
    path = _dict_overrides_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(
        {"schema_version": "code-dictionary.v1", "entries": dict(sorted(entries.items()))},
        ensure_ascii=False,
        indent=2,
    ) + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".code-dict-", suffix=".json.tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


async def edit_code_dictionary_entry(
    db: AsyncSession, key: str, user: User, doc: Any
) -> dict[str, Any]:
    """PUT /code-dictionary/{key} — 오버라이드 업서트 + git dual-write + 감사."""
    if not _DICT_KEY_RE.match(key):
        raise ApiError(422, "DICT_KEY_INVALID", f"잘못된 사전 키입니다: {key}")
    violations = _validate_dict_doc(key, doc)
    if violations:
        raise ApiError(
            422,
            "DICT_DOC_INVALID",
            "사전 항목 검증에 실패했습니다.",
            detail={"violations": violations},
        )

    row = (
        await db.execute(
            select(CodeDictionaryOverride).where(CodeDictionaryOverride.dict_key == key)
        )
    ).scalar_one_or_none()
    if row is None:
        row = CodeDictionaryOverride(dict_key=key, doc=doc, updated_by=user.id)
        db.add(row)
    else:
        row.doc = doc
        row.updated_by = user.id
    await db.flush()

    # git dual-write — 실패 시 DB 롤백 + 507(저장 원자성, concept 편집과 동일 규약)
    all_rows = (await db.execute(select(CodeDictionaryOverride))).scalars().all()
    try:
        _export_dict_overrides_file({r.dict_key: r.doc for r in all_rows})
    except Exception as e:  # noqa: BLE001
        await db.rollback()
        raise ApiError(
            507,
            "CONTENT_EXPORT_FAILED",
            "사전 오버라이드 파일 내보내기에 실패해 저장을 취소했습니다.",
            detail={"reason": str(e)},
        ) from e

    db.add(
        AuditLog(
            actor_id=user.id,
            action="code_dictionary.edit",
            resource=f"code-dictionary/{key}",
            detail={"dict_key": key},
        )
    )
    await db.commit()
    return {"dict_key": key, "doc": doc}


# ---------- 비로그인 열람 게이트 (2026-08-05) ----------

#: 로그인 없이 읽을 수 있는 절 수 — 각 장의 첫 절만 열어 둔다.
FREE_SECTION_COUNT = 1


def redact_concept_for_anonymous(concept: dict) -> dict:
    """비로그인에게는 첫 절만 본문을 주고 나머지는 지운다.

    제목·id는 남긴다 — 목차에서 무엇을 배우는지는 보여야 가입할 이유가 생긴다.
    본문을 프론트에서만 가리면 URL 직접 입력으로 그대로 읽히므로 서버에서 지운다.
    잠금 사실은 `locked`·`locked_section_ids`로 알려 화면이 안내를 그릴 수 있게 한다.
    """
    sections = concept.get("sections") or []
    if len(sections) <= FREE_SECTION_COUNT:
        return concept

    locked_ids: list[str] = []
    out_sections = []
    for i, sec in enumerate(sections):
        if i < FREE_SECTION_COUNT:
            out_sections.append(sec)
            continue
        locked_ids.append(sec.get("id"))
        # 렌더에 필요한 뼈대만 남기고 본문·실습 바인딩을 들어낸다.
        out_sections.append(
            {
                "id": sec.get("id"),
                "title": sec.get("title"),
                "summary": sec.get("summary"),
                "locked": True,
                "body": {},
            }
        )

    return {
        **concept,
        "sections": out_sections,
        "locked": True,
        "locked_section_ids": locked_ids,
    }


def free_section_ids(concept: dict | None) -> list[str]:
    """비로그인이 읽을 수 있는 절 id — 잠금 판정의 기준이 되는 단 하나의 목록."""
    sections = (concept or {}).get("sections") or []
    return [s.get("id") for s in sections[:FREE_SECTION_COUNT] if s.get("id")]


def redact_quiz_for_anonymous(quiz: dict, concept: dict | None) -> dict:
    """비로그인에게는 잠긴 절의 **문항도** 주지 않는다.

    본문과 노트북만 막고 문항을 열어 두면 잠금이 뚫린다 — 점검 문항은 절의 핵심
    판단을 그대로 담고 있고, 블록 배치 문항에는 정답 코드(`full_solution`)까지 들어
    있다. 절 잠금과 같은 기준(free_section_ids)을 쓴다.
    """
    allowed = set(free_section_ids(concept))
    sections = quiz.get("sections") or {}
    kept = {sid: items for sid, items in sections.items() if sid in allowed}
    if len(kept) == len(sections):
        return quiz
    return {**quiz, "sections": kept, "locked": True}


def free_section_cell_ids(concept: dict | None) -> set[str]:
    """무료 열람 절이 참조하는 셀 id 집합. 잠금 판정의 기준이 된다."""
    sections = (concept or {}).get("sections") or []
    ids: set[str] = set()
    for sec in sections[:FREE_SECTION_COUNT]:
        for cell_id in sec.get("binds_cells") or []:
            ids.add(cell_id)
    return ids


def redact_notebook_for_anonymous(notebook_doc: dict, concept: dict | None) -> dict:
    """비로그인에게는 무료 절이 쓰는 셀만 남긴다.

    개념 본문만 지우고 실습을 그대로 두면, 잠긴 절의 코드와 정답이 노트북 응답으로
    새어 나간다 — 절과 셀은 `binds_cells`로 묶여 있으므로 같은 기준으로 자른다.
    """
    allowed = free_section_cell_ids(concept)
    cells = notebook_doc.get("cells") or []
    kept = [c for c in cells if c.get("id") in allowed]
    if len(kept) == len(cells):
        return notebook_doc
    return {**notebook_doc, "cells": kept, "locked": True}
