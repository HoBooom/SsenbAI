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
from app.domains.ops.models import AuditLog, NewsItem
from app.domains.users.models import User
from app.shared.errors import ApiError

FRAMEWORK_ORDER = ("numpy", "pytorch", "tensorflow")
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
    if has_notebook:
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
    d["reveal_on_complete"] = variant.reveal_on_complete
    if variant.hints is not None:
        d["hints"] = variant.hints
    return d


async def get_notebook_doc(db: AsyncSession, lesson: Lesson) -> dict[str, Any]:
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
    variants_by_cell: dict[UUID, dict[str, dict[str, dict[str, Any]]]] = {}
    if cells:
        variants = (
            await db.scalars(
                select(CellVariant).where(CellVariant.cell_id.in_([c.id for c in cells]))
            )
        ).all()
        for v in variants:
            variants_by_cell.setdefault(v.cell_id, {}).setdefault(v.framework, {})[
                v.difficulty
            ] = variant_to_dict(v)

    out_cells: list[dict[str, Any]] = []
    for cell in cells:
        if cell.type == "markdown":
            out_cells.append({"id": cell.cell_key, "type": "markdown", "source": cell.source})
            continue
        fw_map = variants_by_cell.get(cell.id, {})
        out_cells.append(
            {
                "id": cell.cell_key,
                "type": "code",
                "intentional_error": cell.intentional_error,
                "learning_objective": cell.learning_objective,
                "frameworks": {
                    fw: {
                        "variants": {
                            d: fw_map[fw][d] for d in DIFFICULTY_ORDER if d in fw_map[fw]
                        }
                    }
                    for fw in FRAMEWORK_ORDER
                    if fw in fw_map
                },
            }
        )
    return {"schema_version": notebook.schema_version, "cells": out_cells}


# ---------- news.v1 ----------

async def get_news_doc(db: AsyncSession) -> dict[str, Any]:
    items = (
        await db.scalars(select(NewsItem).order_by(NewsItem.date.desc(), NewsItem.news_key))
    ).all()
    return {
        "schema_version": "news.v1",
        "items": [
            {
                "id": n.news_key,
                "category": n.category,
                "level": n.level,
                "title": n.title,
                "summary": n.summary,
                "source": n.source,
                "date": n.date.isoformat(),
                "related_lesson": n.related_lesson,
            }
            for n in items
        ],
    }


# ---------- 콘텐츠 인라인 편집 (F-CONTENT-001 §7) ----------

_EDITABLE_STATUSES = ("draft", "in_review")
_FLOW_BLOCK_TYPES = {"text", "visual", "formula", "code"}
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
        # 5. flow 블록 형식(구조만)
        if has_flow:
            for j, blk in enumerate(flow):
                bloc = f"{loc}.flow[{j}]"
                if not isinstance(blk, dict):
                    v.append(f"{bloc}: 객체가 아님")
                    continue
                t = blk.get("type")
                if t not in _FLOW_BLOCK_TYPES:
                    v.append(f"{bloc}.type: text|visual|formula|code 중 하나여야 함")
                    continue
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


# --- 코드 미니 사전 오버라이드 (2026-07-09) --------------------------------------

_DICT_KEY_RE = re.compile(r"^(entry|param):[A-Za-z_][\w.]{0,150}$")
_DICT_DOC_MAX_BYTES = 20_000
# 오버라이드 가능한 텍스트 필드(정체성 필드 key/kind/library는 편집 불가)
_DICT_ENTRY_FIELDS = {
    "displayName", "summary", "signature", "returns", "example", "caution",
    "officialDocsUrl", "parameters",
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
        elif k == "examples":
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                v.append("doc.examples: 문자열 목록이어야 합니다")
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
