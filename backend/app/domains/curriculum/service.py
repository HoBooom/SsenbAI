"""F-LEARN-001: 콘텐츠 문서 직렬화 (api-spec.md §2 — DB에서 content-schema 문서 재조립).

원본 보존 규칙: JSONB(concept/applied)는 그대로, notebook은 cells+cell_variants에서
재조립하되 원본에 없던 optional 키(distractors/hints)는 응답에서도 생략한다
(픽스처와 deep-equal 보장 — 시드 왕복 검증이 이를 assert).
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.auth.permissions import can_read_unpublished
from app.domains.curriculum.models import Cell, CellVariant, Course, Lesson, Notebook, Track
from app.domains.ops.models import NewsItem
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


def lesson_doc(lesson: Lesson) -> dict[str, Any]:
    track_key = lesson.lesson_id.split(".", 1)[0]
    return {
        "schema_version": "lesson.v1",
        "lesson_id": lesson.lesson_id,
        "metadata": {
            "track": track_key,
            "level": lesson.level,
            "title": lesson.title,
            "slug": lesson.slug,
            "prerequisites": qualify_prerequisites(track_key, lesson.prerequisites),
            "tags": lesson.tags,
            "is_model_lesson": lesson.is_model_lesson,
            "content_version": lesson.content_version,
            "status": lesson.status,
        },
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
