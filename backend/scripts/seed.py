"""데모 시드 (api-spec.md §6) — 멱등(재실행 안전) + 왕복 무손실 검증 내장.

실행: cd backend && .venv/bin/python scripts/seed.py

적재 내용:
  (1) 데모 사용자 3인 (learner/instructor/super_admin, 비번 settings.seed_password)
  (2) _workspace/content/curriculum.json → tracks/courses/lessons 스텁
  (3) cv/image-classifier-cnn 레슨 (published, content_version=1) — concept/applied/viz JSONB
      + notebooks/cells/cell_variants 정규화 적재(variant dict 원본 보존) + content_versions
  (4) news.json → news_items
  (5) 직렬화 왕복 검증: curriculum/lesson/concept/notebook/applied가 원본 픽스처와 deep-diff==0.
      비교 범위: 픽스처 status는 'draft'지만 시드가 published로 발행하므로
      기대값은 해당 레슨 status만 'published'로 치환한 픽스처(그 외 필드는 원본 그대로,
      curriculum LessonRef.description은 빈 값이라 응답에서 키 생략 → 원본과 동형).
"""

from __future__ import annotations

import asyncio
import copy
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402
from sqlalchemy.orm import selectinload  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.core.db import get_sessionmaker  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.domains.auth.models import AuthIdentity  # noqa: E402
from app.domains.curriculum import service as curriculum_service  # noqa: E402
from app.domains.curriculum.models import (  # noqa: E402
    Cell,
    CellVariant,
    ContentVersion,
    Course,
    Lesson,
    Notebook,
    Track,
)
from app.domains.curriculum.schemas import CurriculumDoc, LessonDoc, NewsDoc  # noqa: E402
from app.domains.ops.models import NewsItem  # noqa: E402
from app.domains.users.models import User  # noqa: E402
from app.shared.ltree import lesson_cell_path  # noqa: E402

CONTENT_DIR = ROOT_DIR / "_workspace" / "content"
LESSON_DIR = CONTENT_DIR / "cv" / "image-classifier-cnn"
NEWS_CANDIDATES = (
    CONTENT_DIR / "news.json",
    ROOT_DIR / "frontend" / "src" / "content" / "news.json",
)
REFERENCE_LESSON = "cv.image-classifier-cnn"

SEED_USERS = (
    ("learner@ssenbai.dev", "learner"),
    ("instructor@ssenbai.dev", "instructor"),
    ("admin@ssenbai.dev", "super_admin"),
)


# ---------- 픽스처 로드 ----------

def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_optional(path: Path) -> Any | None:
    return _load(path) if path.exists() else None


def discover_content_lessons() -> list[dict[str, Any]]:
    """`_workspace/content/{track}/{slug}/lesson.json` 스캔 — 콘텐츠가 저작된 모든 레슨.

    notebook.json이 없는 레슨은 개념 전용(concept-only, content-schema §3) — 수학 트랙 기본 유형.
    """
    bundles: list[dict[str, Any]] = []
    for lesson_path in sorted(CONTENT_DIR.glob("*/*/lesson.json")):
        d = lesson_path.parent
        concept = _load_optional(d / "concept.json")
        if concept is None:  # 저작 진행 중(미완성) 디렉터리 — 스킵
            print(f"seed: {d.name} — concept.json 없음(저작 미완성), 스킵")
            continue
        viz = _load_optional(d / "visualizations" / "index.json")
        bundles.append(
            {
                "dir": str(d),
                "lesson": _load(lesson_path),
                "concept": concept,
                "notebook": _load_optional(d / "notebook.json"),
                "applied": _load_optional(d / "applied.json"),
                "viz": viz,
                "viz_assets": load_viz_assets(d, viz),
            }
        )
    return bundles


# 자체완결 위반 검출: 외부 네트워크 참조(스킴 URL) — content-schema §6 게이트
_VIZ_EXTERNAL_RE = re.compile(
    r"""(?:src|href)\s*=\s*["']https?://|url\(\s*["']?https?://""", re.I
)


def load_viz_assets(d: Path, viz: dict[str, Any] | None) -> dict[str, str] | None:
    """visualizations/*.html 적재 + 품질 게이트(외부 참조 금지·sandbox 선언 필수).

    type:"frames"(content-schema §6.1 — 사전 렌더 프레임 이미지)는 HTML이 아니므로
    viz_assets(0006, text/html 서빙)에 넣지 않는다 — 형식 게이트(§8-14·15)만 검증.
    프레임 바이너리 서빙은 [향후] GET /lessons/{id}/visualizations/assets/{path}
    (api-spec §2), MVP 프론트는 mock(public/) 경로로 렌더한다.
    """
    if viz is None:
        return None
    assets: dict[str, str] = {}
    for item in viz.get("items", []):
        viz_id = item.get("id")
        if item.get("type") == "frames":
            validate_viz_frames(d, item)
            continue
        asset = item.get("asset")
        sandbox = item.get("sandbox") or {}
        attrs = sandbox.get("iframe_attrs", "")
        if not attrs or "allow-same-origin" in attrs:
            raise RuntimeError(
                f"{d.name}/{viz_id}: sandbox 선언 누락 또는 allow-same-origin 금지 위반"
            )
        html = (d / "visualizations" / asset).read_text(encoding="utf-8")
        if _VIZ_EXTERNAL_RE.search(html):
            raise RuntimeError(f"{d.name}/{viz_id}: 외부 네트워크 참조 발견(자체완결 위반)")
        assets[viz_id] = html
    if any(p.suffix.lower() == ".gif" for p in (d / "visualizations").rglob("*") if p.is_file()):
        raise RuntimeError(f"{d.name}: visualizations/에 .gif 존재 — 금지(content-schema §8-15)")
    return assets


def validate_viz_frames(d: Path, item: dict[str, Any]) -> None:
    """type:"frames" 형식 게이트(content-schema §8-14) — 산출물 실재·정합만 검증(렌더 미실행)."""
    viz_id = item.get("id")
    viz_dir = d / "visualizations"
    frames = item.get("frames") or {}
    states = frames.get("states") or []
    if not states:
        raise RuntimeError(f"{d.name}/{viz_id}: frames.states 비어있음")
    state_ids = {s.get("id") for s in states}
    if frames.get("default_state") not in state_ids:
        raise RuntimeError(f"{d.name}/{viz_id}: default_state가 states에 없음")
    for s in states:
        frame = s.get("frame", "")
        if not frame.endswith((".webp", ".png")):
            raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: 프레임 확장자 위반(.webp|.png)")
        if not (viz_dir / frame).is_file():
            raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: 프레임 파일 미실재 {frame}")
        if not s.get("alt"):
            raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: alt 누락")
        if len(states) >= 2 and not s.get("label"):
            raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: label 누락(다중 상태)")
        # [additive 2026-07-16] 상태 내부 세부 스텝(상태 버튼 윗줄 step 버튼) —
        # 배열≥2 · 각 step {id,label,frame} · 프레임 실재·확장자 · steps[0].frame == frame(폴백)
        steps = s.get("steps")
        if steps is not None:
            if not isinstance(steps, list) or len(steps) < 2:
                raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: steps는 2개 이상 배열")
            if steps[0].get("frame") != frame:
                raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: steps[0].frame != frame(폴백 불일치)")
            for st in steps:
                if not st.get("id") or not st.get("label"):
                    raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: step id/label 누락")
                sf = st.get("frame", "")
                if not sf.endswith((".webp", ".png")) or not (viz_dir / sf).is_file():
                    raise RuntimeError(f"{d.name}/{viz_id}/{s.get('id')}: step 프레임 위반/미실재 {sf}")
    for clip in frames.get("clips") or []:
        if clip.get("from") not in state_ids or clip.get("to") not in state_ids:
            raise RuntimeError(f"{d.name}/{viz_id}: clip from/to가 states에 없음")
        asset = clip.get("asset", "")
        if not asset.endswith((".webm", ".mp4")) or not (viz_dir / asset).is_file():
            raise RuntimeError(f"{d.name}/{viz_id}: clip 에셋 위반/미실재 {asset}")
    source = frames.get("source", "")
    if not source or not (viz_dir / source).is_file():
        raise RuntimeError(f"{d.name}/{viz_id}: frames.source(.py) 미실재 — 렌더 소스 커밋 필수")


def load_fixtures() -> dict[str, Any]:
    news_path = next((p for p in NEWS_CANDIDATES if p.exists()), None)
    if news_path is None:
        raise FileNotFoundError(f"news.json not found in {[str(p) for p in NEWS_CANDIDATES]}")
    return {
        "curriculum": _load(CONTENT_DIR / "curriculum.json"),
        "content_lessons": discover_content_lessons(),
        # 레거시 키(테스트 호환) — 레퍼런스 레슨
        "lesson": _load(LESSON_DIR / "lesson.json"),
        "concept": _load(LESSON_DIR / "concept.json"),
        "notebook": _load(LESSON_DIR / "notebook.json"),
        "applied": _load(LESSON_DIR / "applied.json"),
        "viz": _load(LESSON_DIR / "visualizations" / "index.json"),
        "news": _load(news_path),
    }


def parse_news_date(raw: str, year: int = 2026) -> date:
    """픽스처 "6월 30일" → date(2026,6,30). ISO 형식도 허용."""
    m = re.fullmatch(r"(\d{1,2})월\s*(\d{1,2})일", raw.strip())
    if m:
        return date(year, int(m.group(1)), int(m.group(2)))
    return date.fromisoformat(raw.strip())


# ---------- 시드 (멱등 upsert) ----------

async def seed_users(db: AsyncSession) -> None:
    pw_hash = hash_password(get_settings().seed_password)
    for email, role in SEED_USERS:
        user = await db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(email=email, name=email.split("@")[0], role=role)
            db.add(user)
            await db.flush()
        else:
            user.role = role
        identity = await db.scalar(
            select(AuthIdentity).where(
                AuthIdentity.user_id == user.id, AuthIdentity.provider == "password"
            )
        )
        if identity is None:
            db.add(AuthIdentity(user_id=user.id, provider="password", password_hash=pw_hash))


async def seed_curriculum(db: AsyncSession, doc: dict[str, Any]) -> None:
    """curriculum.json → tracks/courses/lessons 스텁 (status는 픽스처 그대로).

    upsert 후 픽스처에서 제거된 레슨/코스를 프루닝한다(픽스처가 커리큘럼의 단일 진실원천
    — 미프루닝 시 직렬화 왕복 diff가 깨진다). 삭제는 FK CASCADE로 notebooks/cells/progress까지 정리.
    """
    fixture_lesson_ids: set[str] = {
        f"{t['id']}.{ref['slug']}" for t in doc["tracks"] for lvl in t["levels"] for ref in lvl["lessons"]
    }
    fixture_levels: dict[str, set[str]] = {
        t["id"]: {lvl["level"] for lvl in t["levels"]} for t in doc["tracks"]
    }
    for t_pos, t in enumerate(doc["tracks"]):
        track = await db.scalar(select(Track).where(Track.track_key == t["id"]))
        if track is None:
            track = Track(track_key=t["id"], title=t["title"], position=t_pos)
            db.add(track)
            await db.flush()
        else:
            track.title, track.position = t["title"], t_pos

        for c_pos, lvl in enumerate(t["levels"]):
            course = await db.scalar(
                select(Course).where(Course.track_id == track.id, Course.level == lvl["level"])
            )
            if course is None:
                course = Course(
                    track_id=track.id, level=lvl["level"], title=lvl["title"], position=c_pos
                )
                db.add(course)
                await db.flush()
            else:
                course.title, course.position = lvl["title"], c_pos

            for l_pos, ref in enumerate(lvl["lessons"]):
                lesson_key = f"{t['id']}.{ref['slug']}"
                values = dict(
                    course_id=course.id,
                    track_id=track.id,
                    slug=ref["slug"],
                    title=ref["title"],
                    description=ref.get("description", ""),
                    level=lvl["level"],
                    position=l_pos,
                    is_model_lesson=ref["is_model_lesson"],
                    prerequisites=ref["prerequisites"],  # curriculum 단축형 그대로 보존
                    status=ref["status"],
                    # F-CURR-001 선택 필드 — 픽스처에 없으면 None(직렬화 시 키 생략)
                    curriculum_tags=ref.get("tags"),
                    key_concepts=ref.get("key_concepts"),
                    ai_links=ref.get("ai_links"),
                    sub_topics=ref.get("sub_topics"),
                )
                lesson = await db.scalar(select(Lesson).where(Lesson.lesson_id == lesson_key))
                if lesson is None:
                    db.add(Lesson(lesson_id=lesson_key, tags=[], **values))
                else:
                    for k, v in values.items():
                        setattr(lesson, k, v)

    # 프루닝 — 픽스처에 없는 레슨 삭제(트랙 전체 대상), 이후 빈/제거된 코스 삭제
    await db.flush()
    stale_lessons = (
        await db.scalars(select(Lesson).where(Lesson.lesson_id.not_in(fixture_lesson_ids)))
    ).all()
    for stale in stale_lessons:
        await db.delete(stale)
    await db.flush()
    all_tracks = (await db.scalars(select(Track))).all()
    track_key_by_id = {tr.id: tr.track_key for tr in all_tracks}
    for course in (await db.scalars(select(Course))).all():
        levels = fixture_levels.get(track_key_by_id.get(course.track_id, ""), set())
        if course.level not in levels:
            await db.delete(course)


async def seed_content_lesson(db: AsyncSession, bundle: dict[str, Any]) -> None:
    """저작된 레슨 1개 적재 — status는 lesson.json metadata 그대로(발행은 사람 검수 후 별도).

    notebook.json이 없으면 개념 전용 레슨: notebooks/cells 미생성(기존 것이 있으면 제거).
    """
    meta = bundle["lesson"]["metadata"]
    lesson_key = bundle["lesson"]["lesson_id"]
    lesson = await db.scalar(select(Lesson).where(Lesson.lesson_id == lesson_key))
    if lesson is None:
        raise RuntimeError(f"{lesson_key} 스텁이 없습니다 — seed_curriculum 선행 필요")
    # 정합 가드: curriculum.json(스텁)과 lesson.json metadata의 status 드리프트 방지
    if lesson.status != meta["status"]:
        raise RuntimeError(
            f"{lesson_key} status 불일치 — curriculum.json={lesson.status!r} vs "
            f"lesson.json metadata={meta['status']!r} (두 픽스처를 동기화하라)"
        )
    lesson.tags = meta["tags"]
    lesson.status = meta["status"]
    lesson.content_version = meta["content_version"]
    lesson.concept = bundle["concept"]
    lesson.applied = bundle["applied"]
    lesson.viz_index = bundle["viz"]
    lesson.viz_assets = bundle["viz_assets"]
    await db.flush()

    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    if bundle["notebook"] is None:
        if notebook is not None:  # 개념 전용으로 전환된 경우 정리(cells CASCADE)
            await db.delete(notebook)
        await _upsert_content_version(db, lesson, meta)
        return
    if notebook is None:
        notebook = Notebook(
            lesson_id=lesson.id, schema_version=bundle["notebook"]["schema_version"]
        )
        db.add(notebook)
        await db.flush()

    for pos, cell_doc in enumerate(bundle["notebook"]["cells"]):
        values = dict(
            type=cell_doc["type"],
            position=pos,
            source=cell_doc.get("source"),
            intentional_error=cell_doc.get("intentional_error", False),
            learning_objective=cell_doc.get("learning_objective"),
            path=lesson_cell_path(meta["track"], meta["slug"], cell_doc["id"]),
        )
        cell = await db.scalar(
            select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == cell_doc["id"])
        )
        if cell is None:
            cell = Cell(notebook_id=notebook.id, cell_key=cell_doc["id"], **values)
            db.add(cell)
            await db.flush()
        else:
            for k, v in values.items():
                setattr(cell, k, v)

        for fw, fw_doc in cell_doc.get("frameworks", {}).items():
            for diff, var in fw_doc["variants"].items():
                # 원본 variant dict 보존 적재 — optional 키(distractors/hints)는 없으면 NULL
                v_values = dict(
                    full_solution=var["full_solution"],
                    slots=var["slots"],
                    block_split=var["block_split"],
                    distractors=var.get("distractors"),
                    static_output=var["static_output"],
                    reveal_on_complete=var["reveal_on_complete"],
                    hints=var.get("hints"),
                )
                row = await db.scalar(
                    select(CellVariant).where(
                        CellVariant.cell_id == cell.id,
                        CellVariant.framework == fw,
                        CellVariant.difficulty == diff,
                    )
                )
                if row is None:
                    db.add(CellVariant(cell_id=cell.id, framework=fw, difficulty=diff, **v_values))
                else:
                    for k, v in v_values.items():
                        setattr(row, k, v)

    await _upsert_content_version(db, lesson, meta)


async def _upsert_content_version(db: AsyncSession, lesson: Lesson, meta: dict[str, Any]) -> None:
    version_row = await db.scalar(
        select(ContentVersion).where(
            ContentVersion.lesson_id == lesson.id,
            ContentVersion.version == meta["content_version"],
        )
    )
    published_at = datetime.now(timezone.utc) if meta["status"] == "published" else None
    if version_row is None:
        db.add(
            ContentVersion(
                lesson_id=lesson.id,
                version=meta["content_version"],
                status=meta["status"],
                changelog="seed (scripts/seed.py)",
                published_at=published_at,
            )
        )
    else:
        version_row.status = meta["status"]
        if published_at and version_row.published_at is None:
            version_row.published_at = published_at


async def seed_news(db: AsyncSession, doc: dict[str, Any]) -> None:
    for item in doc["items"]:
        values = dict(
            category=item["category"],
            level=item["level"],
            title=item["title"],
            summary=item["summary"],
            source=item["source"],
            date=parse_news_date(item["date"]),
            related_lesson=item["related_lesson"],
        )
        row = await db.scalar(select(NewsItem).where(NewsItem.news_key == item["id"]))
        if row is None:
            db.add(NewsItem(news_key=item["id"], **values))
        else:
            for k, v in values.items():
                setattr(row, k, v)


# ---------- 진단 뱅크 (F-DIAG-001, assessment.v1 — content-schema §10) ----------

ASSESSMENT_USAGES = {"diagnostic", "lesson_quiz"}
ASSESSMENT_ITEM_TYPES = {
    "math_model_link", "code_reading", "data_eval_judgment",
    "ai_code_verification", "next_prompt_choice", "pipeline_judgment",
}
ASSESSMENT_DIFFICULTIES = {"easy", "medium", "hard"}
ASSESSMENT_ANSWER_FORMATS = {"single_choice", "multi_choice", "block_placement"}
ASSESSMENT_STATUSES = {"draft", "in_review", "approved", "published"}


def discover_assessment_banks() -> list[dict[str, Any]]:
    """`_workspace/content/assessments/*.json`(assessment.v1) 스캔.

    뱅크 파일은 병렬 저작 중일 수 있다 — 디렉토리/파일 부재는 경고 후 스킵(에러 금지).
    """
    d = CONTENT_DIR / "assessments"
    if not d.is_dir():
        print("seed: _workspace/content/assessments/ 없음 — 진단 뱅크 시드 스킵(저작 진행 중)")
        return []
    banks: list[dict[str, Any]] = []
    for path in sorted(d.glob("*.json")):
        doc = _load(path)
        if doc.get("schema_version") != "assessment.v1":
            print(f"seed: assessments/{path.name} — schema_version != assessment.v1, 스킵")
            continue
        banks.append(doc)
    if not banks:
        print("seed: assessments/에 assessment.v1 파일 없음 — 진단 뱅크 시드 스킵")
    return banks


def validate_assessment_items(
    items: list[dict[str, Any]], existing_lesson_ids: set[str]
) -> None:
    """게이트 라이트 단언(content-schema §10 게이트 17~19 발췌) — 위반 시 명확한 에러로 중단."""
    seen_ids: set[str] = set()
    for item in items:
        key = item.get("id") or "<no-id>"

        def fail(msg: str) -> None:
            raise RuntimeError(f"assessment 게이트 위반 [{key}]: {msg}")

        if not item.get("id"):
            fail("id 누락")
        if key in seen_ids:
            fail("id 중복 — 전역 유일 위반 (게이트 17)")
        seen_ids.add(key)

        usage = item.get("usage") or []
        if not usage or not set(usage) <= ASSESSMENT_USAGES:
            fail(f"usage enum 위반: {usage} (게이트 17)")
        if item.get("item_type") not in ASSESSMENT_ITEM_TYPES:
            fail(f"item_type enum 위반: {item.get('item_type')} (게이트 17)")
        if item.get("difficulty") not in ASSESSMENT_DIFFICULTIES:
            fail(f"difficulty enum 위반: {item.get('difficulty')} (게이트 17)")
        if item.get("answer_format") not in ASSESSMENT_ANSWER_FORMATS:
            fail(f"answer_format enum 위반: {item.get('answer_format')} (게이트 17)")
        if item.get("status", "draft") not in ASSESSMENT_STATUSES:
            fail(f"status enum 위반: {item.get('status')} (게이트 17)")
        if not item.get("concept_tags"):
            fail("concept_tags 1개 이상 필수 (게이트 17)")
        if not (item.get("stem_md") or "").strip():
            fail("stem_md 비어있음 (게이트 17)")

        options = item.get("options") or []
        if item["answer_format"] == "single_choice":
            corrects = [o for o in options if o.get("correct") is True]
            if len(corrects) != 1:
                fail(f"single_choice 정답이 {len(corrects)}개 — 정확히 1개 필수 (게이트 18)")
            for o in options:
                if not o.get("correct") and not (o.get("explanation_md") or "").strip():
                    fail(f"오답 옵션 '{o.get('id')}'에 explanation_md 누락 (게이트 18)")

        binds = item.get("binds_lesson")
        if binds and binds not in existing_lesson_ids:
            fail(f"binds_lesson 미실존 레슨: {binds} (게이트 19)")


async def seed_assessments(db: AsyncSession, banks: list[dict[str, Any]] | None = None) -> None:
    """assessment.v1 뱅크 → diagnostic_items 업서트(item_key 기준) + 프룬.

    seed_curriculum 이후 실행 필수(binds_lesson 실존 검증이 lessons를 참조).
    banks 미지정 시 디스크에서 발견 — 파일 부재는 경고 후 스킵(병렬 저작 중 가정).
    """
    from app.domains.diagnostics.models import DiagnosticItem

    if banks is None:
        banks = discover_assessment_banks()
    if not banks:
        return

    all_items = [item for bank in banks for item in bank.get("items", [])]
    existing_lesson_ids = set((await db.scalars(select(Lesson.lesson_id))).all())
    validate_assessment_items(all_items, existing_lesson_ids)

    fixture_keys = {item["id"] for item in all_items}
    for item in all_items:
        values = dict(
            usage=item.get("usage") or ["diagnostic"],
            item_type=item["item_type"],
            difficulty=item["difficulty"],
            concept_tags=item["concept_tags"],
            gap_tag=item.get("gap_tag"),  # 뱅크 문안(부재 시 채점이 concept_tags[0] 폴백)
            binds_lesson=item.get("binds_lesson"),
            stem_md=item["stem_md"],
            stimulus=item.get("stimulus"),
            answer_format=item["answer_format"],
            options=item.get("options"),
            block_placement=item.get("block_placement"),
            explanation_md=item.get("explanation_md"),
            status=item.get("status", "draft"),
            content_version=item.get("content_version", 1),
        )
        row = await db.scalar(
            select(DiagnosticItem).where(DiagnosticItem.item_key == item["id"])
        )
        if row is None:
            db.add(DiagnosticItem(item_key=item["id"], **values))
        else:
            for k, v in values.items():
                setattr(row, k, v)

    await db.flush()
    stale = (
        await db.scalars(
            select(DiagnosticItem).where(DiagnosticItem.item_key.not_in(fixture_keys))
        )
    ).all()
    for row in stale:
        await db.delete(row)
    print(f"seed: diagnostic items={len(all_items)} (banks={len(banks)}, pruned={len(stale)})")


async def seed_code_dictionary_overrides(db: AsyncSession) -> None:
    """code-dictionary-overrides.json → 업서트(2026-07-09) — 관리자 사전 편집분 재시드 무손실."""
    from app.domains.curriculum.models import CodeDictionaryOverride

    path = Path(get_settings().content_dir) / "code-dictionary-overrides.json"
    if not path.exists():
        return
    doc = json.loads(path.read_text(encoding="utf-8"))
    entries = doc.get("entries") or {}
    if not isinstance(entries, dict):
        return
    existing = {
        r.dict_key: r
        for r in (await db.execute(select(CodeDictionaryOverride))).scalars().all()
    }
    for key, entry_doc in entries.items():
        row = existing.get(key)
        if row is None:
            db.add(CodeDictionaryOverride(dict_key=key, doc=entry_doc))
        else:
            row.doc = entry_doc
    await db.flush()


async def seed_all(db: AsyncSession, fixtures: dict[str, Any] | None = None) -> dict[str, Any]:
    fixtures = fixtures or load_fixtures()
    await seed_users(db)
    await seed_curriculum(db, fixtures["curriculum"])
    for bundle in fixtures["content_lessons"]:
        await seed_content_lesson(db, bundle)
    await seed_news(db, fixtures["news"])
    await seed_assessments(db)  # seed_curriculum 이후(binds_lesson 실존 검증)
    await seed_code_dictionary_overrides(db)
    await db.commit()
    return fixtures


# ---------- 왕복 무손실 검증 ----------

def deep_diff(actual: Any, expected: Any, path: str = "$") -> list[str]:
    if isinstance(actual, bool) != isinstance(expected, bool) or (
        not isinstance(actual, type(expected)) and not isinstance(expected, type(actual))
    ):
        return [f"{path}: type {type(actual).__name__} != {type(expected).__name__}"]
    if isinstance(actual, dict):
        diffs: list[str] = []
        for key in sorted(actual.keys() | expected.keys()):
            if key not in actual:
                diffs.append(f"{path}.{key}: 직렬화 결과에 없음")
            elif key not in expected:
                diffs.append(f"{path}.{key}: 원본 픽스처에 없음")
            else:
                diffs += deep_diff(actual[key], expected[key], f"{path}.{key}")
        return diffs
    if isinstance(actual, list):
        if len(actual) != len(expected):
            return [f"{path}: len {len(actual)} != {len(expected)}"]
        diffs = []
        for i, (a, e) in enumerate(zip(actual, expected)):
            diffs += deep_diff(a, e, f"{path}[{i}]")
        return diffs
    if actual != expected:
        return [f"{path}: {actual!r} != {expected!r}"]
    return []


async def verify_roundtrip(db: AsyncSession, fixtures: dict[str, Any]) -> list[str]:
    """직렬화 왕복 무손실 — 픽스처(curriculum.json + 각 레슨 번들) 그대로와 비교.

    status는 치환 없이 픽스처 원본 기준(curriculum.json ↔ lesson.json metadata 일치는
    seed_content_lesson의 정합 가드가 보장).
    """
    diffs: list[str] = []

    curriculum_doc = await curriculum_service.get_curriculum_doc(db)
    CurriculumDoc.model_validate(curriculum_doc)  # 계약 shape 검증
    diffs += deep_diff(curriculum_doc, fixtures["curriculum"], "curriculum")

    for bundle in fixtures["content_lessons"]:
        key = bundle["lesson"]["lesson_id"]
        lesson = await db.scalar(
            select(Lesson)
            .options(selectinload(Lesson.notebook))
            .where(Lesson.lesson_id == key)
        )
        if lesson is None:
            diffs.append(f"{key}: DB에 없음")
            continue
        lesson_doc = curriculum_service.lesson_doc(lesson)
        LessonDoc.model_validate(lesson_doc)
        diffs += deep_diff(lesson_doc, bundle["lesson"], f"{key}.lesson")
        diffs += deep_diff(lesson.concept, bundle["concept"], f"{key}.concept")
        if bundle["applied"] is not None:
            diffs += deep_diff(lesson.applied, bundle["applied"], f"{key}.applied")
        elif lesson.applied is not None:
            diffs.append(f"{key}.applied: 픽스처에 없는데 DB에 존재")
        if bundle["notebook"] is not None:
            notebook_doc = await curriculum_service.get_notebook_doc(db, lesson)
            diffs += deep_diff(notebook_doc, bundle["notebook"], f"{key}.notebook")

    news_doc = await curriculum_service.get_news_doc(db)
    NewsDoc.model_validate(news_doc)  # news는 날짜를 ISO로 정규화하므로 shape만 검증

    return diffs


async def main() -> None:
    fixtures = load_fixtures()
    async with get_sessionmaker()() as db:
        await seed_all(db, fixtures)
        diffs = await verify_roundtrip(db, fixtures)
        for d in diffs:
            print(f"DIFF {d}")
        assert not diffs, f"왕복 무손실 검증 실패: deep-diff {len(diffs)}건"
        lessons_summary = ", ".join(
            f"{b['lesson']['lesson_id']}({b['lesson']['metadata']['status']}"
            f"{',concept-only' if b['notebook'] is None else ''})"
            for b in fixtures["content_lessons"]
        )
        print(
            "seed OK — users=3, curriculum tracks="
            f"{len(fixtures['curriculum']['tracks'])}, "
            f"content lessons=[{lessons_summary}], "
            f"news items={len(fixtures['news']['items'])}, roundtrip deep-diff=0"
        )


if __name__ == "__main__":
    asyncio.run(main())
