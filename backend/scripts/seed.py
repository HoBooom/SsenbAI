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

import argparse
import asyncio
import copy
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import delete, select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402
from sqlalchemy.orm import selectinload  # noqa: E402

from app.core.config import LOCAL_DB_HOSTS, database_host, get_settings  # noqa: E402
from app.core.db import get_sessionmaker  # noqa: E402
from app.core.redis import get_redis  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.domains.auth.models import AuthIdentity  # noqa: E402
from app.domains.curriculum import service as curriculum_service  # noqa: E402
from app.domains.curriculum.models import (  # noqa: E402
    CellVariant,
    ContentVersion,
    Course,
    Lesson,
    Notebook,
    Track,
)
from app.domains.curriculum.schemas import (  # noqa: E402
    IMPLEMENTATION_ROLES,
    PRESERVED_ONLY_STACKS,
    STACKS,
    CurriculumDoc,
    LessonDoc,
    NewsDoc,
)
from app.domains.curriculum.writer import write_notebook_cells  # noqa: E402
from app.domains.ops.models import NewsItem  # noqa: E402
from app.domains.papers.content import (  # noqa: E402
    PaperCacheInvalidator,
    PaperContentCatalog,
    import_paper_content,
    load_paper_content,
)
from app.domains.users.models import User  # noqa: E402
from app.shared import cache  # noqa: E402

CONTENT_DIR = ROOT_DIR / "_workspace" / "content"
LESSON_DIR = CONTENT_DIR / "cv" / "image-classifier-cnn"
NEWS_CANDIDATES = (
    CONTENT_DIR / "news.json",
    ROOT_DIR / "frontend" / "src" / "content" / "news.json",
)
REFERENCE_LESSON = "cv.image-classifier-cnn"
NEWS_PUBLIC_FIELDS = (
    "id",
    "week_start",
    "rank",
    "tags",
    "title",
    "tldr",
    "source_name",
    "original_url",
    "source_published_at",
)

# 개발용 데모 계정 — 비밀번호가 settings.seed_password로 고정이라
# **운영 DB에는 절대 들어가면 안 된다**(profile=production에서 생성하지 않는다).
SEED_USERS = (
    ("learner@ssenbai.dev", "learner"),
    ("instructor@ssenbai.dev", "instructor"),
    ("admin@ssenbai.dev", "super_admin"),
)

#: 운영 시드가 만드는 유일한 계정 — 논문 콘텐츠의 reviewer/publisher 귀속에
#: 사용자 행이 필요해서 둔다. **비밀번호 identity를 만들지 않으므로 로그인 불가**이며,
#: 운영자는 정식 가입 후 역할을 올려 쓴다.
SYSTEM_PUBLISHER_EMAIL = "system@ssenbai.local"


# ---------- 픽스처 로드 ----------

def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_optional(path: Path) -> Any | None:
    return _load(path) if path.exists() else None


# ---------- 레거시 어댑터 (계약 §3.4 / D3) ----------
# 저장소의 모든 픽스처가 implementations[]로 이관되면 이 블록을 통째로 삭제한다.
# 현재 저장소 픽스처는 전부 이관 완료 상태이며, 이 어댑터는 미이관 외부 픽스처용 안전망이다.
_LEGACY_FRAMEWORK_ORDER = ("numpy", "pytorch", "tensorflow")
_LEGACY_ROLE = {"numpy": "scratch"}  # 그 외 전부 practice — content-schema §4.0 이관 규칙


def normalize_notebook_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    """입력 2형태(frameworks{} | implementations[]) → 내부 1형태(implementations[]).

    이미 implementations[]인 문서는 그대로 반환한다(무연산). frameworks{}만 있는
    문서는 등록 순서대로 배열화하되 archived 판단은 하지 않는다 — 어떤 구현을
    보존·미렌더로 둘지는 저작 결정이며 코드가 추측하지 않는다(계약 D4).

    적재와 왕복 검증이 **같은 정규화 결과**를 봐야 무손실이 성립하므로,
    픽스처 로드 직후 1회만 적용한다.
    """
    if doc is None:
        return None
    for cell in doc.get("cells", []):
        if cell.get("type") != "code":
            continue
        has_impl = "implementations" in cell
        has_legacy = "frameworks" in cell
        if has_impl and has_legacy:
            raise RuntimeError(
                f"셀 {cell.get('id')}: implementations[]와 frameworks{{}}가 공존 — 이중 형태 금지"
            )
        if has_impl:
            _assert_stacks(cell["id"], cell["implementations"], archived=False)
            _assert_stacks(cell["id"], cell.get("archived_implementations", []), archived=True)
            continue
        if not has_legacy:
            continue
        fws = cell.pop("frameworks")
        ordered = [f for f in _LEGACY_FRAMEWORK_ORDER if f in fws]
        ordered += sorted(k for k in fws if k not in _LEGACY_FRAMEWORK_ORDER)
        cell["implementations"] = [
            {
                "stack": stack,
                "role": _LEGACY_ROLE.get(stack, "practice"),
                "variants": fws[stack]["variants"],
            }
            for stack in ordered
        ]
        _assert_stacks(cell["id"], cell["implementations"], archived=False)
    return doc


def _assert_stacks(cell_id: str, impls: list[dict[str, Any]], *, archived: bool) -> None:
    """저작 게이트 — 위반 시 시드 실패(= 게이트 반려).

    등록 enum 검사는 archived 여부와 무관한 단일 규칙이다. 그 위에 보존 전용 스택
    (content-schema §4.0 — 신규 저작 금지)은 archived_implementations[]에만 허용한다.
    """
    for impl in impls:
        stack = impl.get("stack")
        if impl.get("role") not in IMPLEMENTATION_ROLES:
            raise RuntimeError(f"셀 {cell_id}: 미등록 role {impl.get('role')!r}")
        if stack not in STACKS:
            raise RuntimeError(f"셀 {cell_id}: 미등록 stack {stack!r}")
        if not archived and stack in PRESERVED_ONLY_STACKS:
            raise RuntimeError(
                f"셀 {cell_id}: {stack!r}는 보존 전용 스택 — 신규 저작 금지. "
                f"기존 저작분은 archived_implementations[]로만 유지할 수 있다(content-schema §4.0)."
            )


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
                "notebook": normalize_notebook_doc(_load_optional(d / "notebook.json")),
                "applied": _load_optional(d / "applied.json"),
                "viz": viz,
                "viz_assets": load_viz_assets(d, viz),
                # golden/ 실재 = manifest의 golden 선언 근거(0012). MVP는 골든 미사용이므로
                # 신규 저작 레슨에는 이 디렉터리가 없다.
                "has_golden": (d / "golden").is_dir(),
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
        sandbox = item.get("sandbox")
        if not isinstance(sandbox, dict):
            raise RuntimeError(f"{d.name}/{viz_id}: sandbox 선언 누락 또는 형식 위반")

        # content-schema §6.3: 저작자는 max_height_px만 선언해도 된다.
        # iframe_attrs는 렌더러가 allow-scripts로 고정하며 콘텐츠 값은 읽지 않지만,
        # 남아 있는 레거시 선언이 보안 계약과 정면으로 충돌하는 경우는 계속 반려한다.
        attrs = sandbox.get("iframe_attrs")
        if attrs is not None and not isinstance(attrs, str):
            raise RuntimeError(f"{d.name}/{viz_id}: sandbox.iframe_attrs 형식 위반")
        if attrs is not None and "allow-same-origin" in attrs.split():
            raise RuntimeError(f"{d.name}/{viz_id}: allow-same-origin 금지 위반")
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


def _assert_related_lessons(bundles: list[dict[str, Any]]) -> None:
    """related_lessons는 저작 콘텐츠가 실재하는 레슨만 가리킨다(content-schema §2) —
    학습 페이지가 대상 개념 문서를 탭으로 띄우므로 스텁 참조는 즉시 깨진 링크다."""
    authored = {b["lesson"]["lesson_id"] for b in bundles}
    for b in bundles:
        key = b["lesson"]["lesson_id"]
        for ref in b["lesson"]["metadata"].get("related_lessons") or []:
            target = ref.get("lesson_id")
            if target not in authored:
                raise RuntimeError(
                    f"{key}: related_lessons가 저작되지 않은 레슨을 가리킴 — {target!r}"
                )
            if target == key:
                raise RuntimeError(f"{key}: related_lessons 자기 참조")


def load_fixtures() -> dict[str, Any]:
    news_path = next((p for p in NEWS_CANDIDATES if p.exists()), None)
    if news_path is None:
        raise FileNotFoundError(f"news.json not found in {[str(p) for p in NEWS_CANDIDATES]}")
    content_lessons = discover_content_lessons()
    _assert_related_lessons(content_lessons)
    return {
        "curriculum": _load(CONTENT_DIR / "curriculum.json"),
        "content_lessons": content_lessons,
        # 레거시 키(테스트 호환) — 레퍼런스 레슨
        "lesson": _load(LESSON_DIR / "lesson.json"),
        "concept": _load(LESSON_DIR / "concept.json"),
        "notebook": normalize_notebook_doc(_load(LESSON_DIR / "notebook.json")),
        "applied": _load(LESSON_DIR / "applied.json"),
        "viz": _load(LESSON_DIR / "visualizations" / "index.json"),
        "news": _load(news_path),
        "papers": load_paper_content(CONTENT_DIR),
    }


def parse_news_date(raw: str, year: int = 2026) -> date:
    """픽스처 "6월 30일" → date(2026,6,30). ISO 형식도 허용."""
    m = re.fullmatch(r"(\d{1,2})월\s*(\d{1,2})일", raw.strip())
    if m:
        return date(year, int(m.group(1)), int(m.group(2)))
    return date.fromisoformat(raw.strip())


def public_news_doc(doc: dict[str, Any]) -> dict[str, Any]:
    """Canonical news.v2를 검증하고 공개 9개 필드만 추출한다."""
    if not isinstance(doc, dict):
        raise ValueError("news 문서는 객체여야 합니다")
    unknown_doc_keys = set(doc) - {"schema_version", "items"}
    if unknown_doc_keys:
        raise ValueError(f"news.v2 wrapper의 알 수 없는 키: {sorted(unknown_doc_keys)}")

    raw_items = doc.get("items")
    if not isinstance(raw_items, list):
        raise ValueError("news.v2 items는 배열이어야 합니다")
    public_items: list[dict[str, Any]] = []
    allowed_item_keys = set(NEWS_PUBLIC_FIELDS) | {"evidence_urls"}
    for position, raw in enumerate(raw_items):
        if not isinstance(raw, dict):
            raise ValueError(f"news.v2 items[{position}]는 객체여야 합니다")
        unknown = set(raw) - allowed_item_keys
        if unknown:
            raise ValueError(
                f"news.v2 items[{position}]의 알 수 없는 키: {sorted(unknown)}"
            )
        evidence_urls = raw.get("evidence_urls")
        tldr = raw.get("tldr")
        if (
            not isinstance(evidence_urls, list)
            or not isinstance(tldr, list)
            or len(evidence_urls) != len(tldr)
        ):
            raise ValueError(
                f"news.v2 items[{position}] evidence_urls는 TLDR과 같은 개수여야 합니다"
            )
        for evidence_url in evidence_urls:
            if not isinstance(evidence_url, str) or not evidence_url.startswith("https://"):
                raise ValueError(
                    f"news.v2 items[{position}] evidence_urls는 절대 HTTPS URL이어야 합니다"
                )
        public_items.append({field: raw.get(field) for field in NEWS_PUBLIC_FIELDS})

    validated = NewsDoc.model_validate(
        {"schema_version": doc.get("schema_version"), "items": public_items}
    )
    public_doc = validated.model_dump(mode="json")

    by_week: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in public_doc["items"]:
        by_week[item["week_start"]].append(item)
    for week_start, week_items in by_week.items():
        if len(week_items) != 10:
            raise ValueError(f"{week_start}: canonical news는 주차당 정확히 10건이어야 합니다")
        if {item["rank"] for item in week_items} != set(range(1, 11)):
            raise ValueError(f"{week_start}: canonical news 순위는 정확히 1..10이어야 합니다")
        counts = Counter(tag for item in week_items for tag in item["tags"])
        required = {"AI 기술": 5, "AI 사회": 2, "GitHub": 2}
        shortfall = {
            tag: minimum - counts[tag]
            for tag, minimum in required.items()
            if counts[tag] < minimum
        }
        if shortfall:
            raise ValueError(f"{week_start}: canonical news 필수 태그 부족: {shortfall}")

    public_doc["items"].sort(
        key=lambda item: (item["week_start"], -item["rank"]), reverse=True
    )
    return public_doc


# ---------- 시드 (멱등 upsert) ----------

async def seed_system_publisher(db: AsyncSession) -> User:
    """운영 프로파일 — 로그인 불가한 발행 귀속 계정만 보장한다."""
    user = await db.scalar(select(User).where(User.email == SYSTEM_PUBLISHER_EMAIL))
    if user is None:
        user = User(email=SYSTEM_PUBLISHER_EMAIL, name="SsenbAI System", role="super_admin")
        db.add(user)
        await db.flush()
    else:
        user.role = "super_admin"
    return user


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
    # 선택 키 — 없으면 NULL로 되돌려 왕복 시 키 생략을 보존한다(0014)
    lesson.related_lessons = meta.get("related_lessons")
    lesson.status = meta["status"]
    lesson.content_version = meta["content_version"]
    lesson.concept = bundle["concept"]
    lesson.applied = bundle["applied"]
    lesson.viz_index = bundle["viz"]
    lesson.viz_assets = bundle["viz_assets"]
    lesson.has_golden = bundle["has_golden"]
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

    # 셀·변형 적재 + 프루닝은 공용 writer가 소유한다(§4.2) — 인라인 편집(edit_notebook)과
    # 같은 함수를 호출해야 시드본과 편집본이 갈라지지 않는다.
    await write_notebook_cells(
        db,
        notebook,
        track=meta["track"],
        slug=meta["slug"],
        cells=bundle["notebook"]["cells"],
    )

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
    public_doc = public_news_doc(doc)
    canonical_keys = {item["id"] for item in public_doc["items"]}
    await db.execute(delete(NewsItem).where(NewsItem.news_key.not_in(canonical_keys)))

    for item in public_doc["items"]:
        values = dict(
            week_start=date.fromisoformat(item["week_start"]),
            rank=item["rank"],
            tags=item["tags"],
            title=item["title"],
            tldr=item["tldr"],
            source_name=item["source_name"],
            original_url=item["original_url"],
            source_published_at=date.fromisoformat(item["source_published_at"]),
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
    "concept_check",
}
ASSESSMENT_DIFFICULTIES = {"easy", "medium", "hard"}
ASSESSMENT_ANSWER_FORMATS = {
    "single_choice", "multi_choice", "block_placement", "true_false"
}
ASSESSMENT_STATUSES = {"draft", "in_review", "approved", "published"}
CHOICE_FORMATS = {"single_choice", "true_false"}


def discover_assessment_banks() -> list[dict[str, Any]]:
    """assessment.v1 문서 스캔 — 진단 뱅크 + 레슨 퀴즈 **두 경로 모두**.

    - 진단 뱅크: `_workspace/content/assessments/*.json` (레슨 독립)
    - 레슨 퀴즈: `_workspace/content/{track}/{slug}/assessment.json` (content-schema §10)

    둘 다 병렬 저작 중일 수 있다 — 부재는 경고 후 스킵(에러 금지).
    """
    banks: list[dict[str, Any]] = []

    d = CONTENT_DIR / "assessments"
    if not d.is_dir():
        print("seed: _workspace/content/assessments/ 없음 — 진단 뱅크 시드 스킵(저작 진행 중)")
    else:
        # 한 단계 하위 디렉토리까지 본다 — `mvp-subjects/`처럼 레슨이 아직 없는 과목의
        # 선행 저작분이 여기 산다(F-DIAG-002 §8.7.1).
        for path in sorted([*d.glob("*.json"), *d.glob("*/*.json")]):
            doc = _load(path)
            if doc.get("schema_version") != "assessment.v1":
                rel = path.relative_to(d)
                print(f"seed: assessments/{rel} — schema_version != assessment.v1, 스킵")
                continue
            banks.append(doc)

    quiz_files = sorted(CONTENT_DIR.glob("*/*/assessment.json"))
    for path in quiz_files:
        doc = _load(path)
        rel = f"{path.parent.parent.name}/{path.parent.name}"
        if doc.get("schema_version") != "assessment.v1":
            print(f"seed: {rel}/assessment.json — schema_version != assessment.v1, 스킵")
            continue
        banks.append(doc)
    if quiz_files:
        print(f"seed: 레슨 퀴즈 파일 {len(quiz_files)}건 발견")

    if not banks:
        print("seed: assessment.v1 파일 없음 — 문항 시드 스킵")
    return banks


def lesson_binding_index() -> dict[str, dict[str, set[str]]]:
    """레슨별 바인딩 사전 — `{lesson_id: {"sections": {...}, "viz": {...}}}`.

    G20(bound_section 실존)·G22(viz_ref 실존) 검증의 근거. lesson.json의 `lesson_id`가
    정본 키이고, 없으면 `{track}.{slug}` 관례로 유도한다.
    """
    index: dict[str, dict[str, set[str]]] = {}
    for lesson_path in sorted(CONTENT_DIR.glob("*/*/lesson.json")):
        d = lesson_path.parent
        lesson = _load(lesson_path)
        lesson_id = lesson.get("lesson_id") or f"{d.parent.name}.{d.name}"
        concept = _load_optional(d / "concept.json") or {}
        viz = _load_optional(d / "visualizations" / "index.json") or {}
        index[lesson_id] = {
            "sections": {s.get("id") for s in concept.get("sections", []) if s.get("id")},
            "viz": {v.get("id") for v in viz.get("items", []) if v.get("id")},
        }
    return index


def validate_assessment_items(
    items: list[dict[str, Any]],
    existing_lesson_ids: set[str],
    bindings: dict[str, dict[str, set[str]]] | None = None,
) -> None:
    """게이트 라이트 단언(content-schema §10 게이트 17~19 + 계약 G20~G22).

    위반 시 명확한 에러로 중단한다. `bindings`(레슨별 섹션·시각자료 id)는 레슨 퀴즈
    게이트에만 쓰이며, 미지정이면 해당 게이트를 건너뛴다(진단 뱅크 전용 호출 경로).
    """
    bindings = bindings or {}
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
        fmt = item["answer_format"]
        if fmt in CHOICE_FORMATS:
            corrects = [o for o in options if o.get("correct") is True]
            if len(corrects) != 1:
                fail(f"{fmt} 정답이 {len(corrects)}개 — 정확히 1개 필수 (게이트 18)")
            for o in options:
                if not o.get("correct") and not (o.get("explanation_md") or "").strip():
                    fail(f"오답 옵션 '{o.get('id')}'에 explanation_md 누락 (게이트 18)")
        if fmt == "true_false":
            # OX는 O/X 2버튼으로 렌더된다 — 선택지 개수·id가 곧 렌더 계약이다 (G21).
            if [o.get("id") for o in options] != ["o", "x"]:
                fail(f"true_false는 options가 id 'o','x' 두 개여야 함: {[o.get('id') for o in options]} (G21)")

        binds = item.get("binds_lesson")
        if binds and binds not in existing_lesson_ids and "lesson_quiz" in usage:
            # 레슨 화면에 붙을 문항이 없는 레슨을 가리키면 갈 곳이 없다 — 차단.
            fail(f"binds_lesson 미실존 레슨: {binds} (게이트 19)")
        # 진단 전용 문항은 아직 저작되지 않은 레슨을 **예약 id**로 가리킬 수 있다
        # (dl·llm·mlops — F-DIAG-002 §8.7.1). 진단은 레슨 없이도 출제되므로 통과시키고,
        # 적재 시각에 binds_lesson을 비워 담는다(추천 링크 없음 → 프론트 /curriculum 폴백).

        if "lesson_quiz" in usage:
            section = item.get("bound_section")
            if not binds:
                fail("lesson_quiz는 binds_lesson 필수 (G20)")
            if not section:
                fail("lesson_quiz는 bound_section 필수 (게이트 19 · G20)")
            known = bindings.get(binds)
            if known is not None and section not in known["sections"]:
                fail(
                    f"bound_section '{section}'이 {binds}의 concept.json sections에 없음 (G20)"
                )

        viz_ref = item.get("viz_ref")
        if viz_ref:
            if not binds:
                fail("viz_ref를 쓰려면 binds_lesson이 있어야 함 (G22)")
            known = bindings.get(binds)
            if known is not None and viz_ref not in known["viz"]:
                fail(f"viz_ref '{viz_ref}'가 {binds}의 visualizations/index.json에 없음 (G22)")


async def seed_assessments(db: AsyncSession, banks: list[dict[str, Any]] | None = None) -> None:
    """assessment.v1 뱅크 → diagnostic_items 업서트(item_key 기준) + 프룬.

    seed_curriculum 이후 실행 필수(binds_lesson 실존 검증이 lessons를 참조).
    banks 미지정 시 디스크에서 발견 — 파일 부재는 경고 후 스킵(병렬 저작 중 가정).
    """
    from app.domains.diagnostics.models import DiagnosticItem
    from app.domains.diagnostics.subjects import subject_of

    if banks is None:
        banks = discover_assessment_banks()
    if not banks:
        return

    all_items = [item for bank in banks for item in bank.get("items", [])]
    existing_lesson_ids = set((await db.scalars(select(Lesson.lesson_id))).all())
    validate_assessment_items(all_items, existing_lesson_ids, lesson_binding_index())

    fixture_keys = {item["id"] for item in all_items}
    reserved = 0
    subject_counts: dict[str, int] = {}
    for item in all_items:
        # 과목은 예약 바인딩을 비우기 **전에** 산출한다 — 접두사가 곧 과목이다.
        subject = subject_of(item.get("binds_lesson"), item.get("concept_tags"))
        binds = item.get("binds_lesson")
        if binds and binds not in existing_lesson_ids:
            binds = None  # 예약 lesson_id(미저작) — 추천 링크로 쓸 수 없다
            reserved += 1
        if subject:
            subject_counts[subject] = subject_counts.get(subject, 0) + 1
        values = dict(
            usage=item.get("usage") or ["diagnostic"],
            subject=subject,
            item_type=item["item_type"],
            difficulty=item["difficulty"],
            concept_tags=item["concept_tags"],
            gap_tag=item.get("gap_tag"),  # 뱅크 문안(부재 시 채점이 concept_tags[0] 폴백)
            binds_lesson=binds,
            bound_section=item.get("bound_section"),
            stem_md=item["stem_md"],
            stimulus=item.get("stimulus"),
            answer_format=item["answer_format"],
            options=item.get("options"),
            block_placement=item.get("block_placement"),
            explanation_md=item.get("explanation_md"),
            hint_md=item.get("hint_md"),
            viz_ref=item.get("viz_ref"),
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
    pools = ", ".join(f"{k}={v}" for k, v in sorted(subject_counts.items()))
    print(f"seed: diagnostic items={len(all_items)} (banks={len(banks)}, pruned={len(stale)})")
    print(f"seed: 진단 과목 풀 — {pools or '없음'} (예약 바인딩 비움={reserved})")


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


async def _invalidate_papers_cache() -> None:
    """Paper 발행 시 learner cache key/tag를 무효화한다 — 실패해도 시드를 멈추지 않는다.

    캐시는 최적화지 진실원천이 아니다. 그런데 이 호출이 예외를 던지면
    import_paper_content 안에서 터져 뒤따르는 db.commit()이 실행되지 않고,
    **발행 자체가 통째로 롤백된다.** 실제로 로컬에서 운영 DB에 시드할 때
    (Redis가 Render 내부 전용이라 닿지 않음) 논문 31건 발행이 조용히 사라졌다.
    닿지 않는 캐시 때문에 콘텐츠가 안 올라가는 쪽이 훨씬 나쁘므로, 실패는
    경고만 남기고 넘어간다 — 조용히 삼키지는 않는다.
    """
    try:
        redis = get_redis()
        await cache.invalidate(redis, "papers")
        await cache.invalidate(redis, "/papers")
    except Exception as e:  # noqa: BLE001 — 캐시 종류를 가리지 않고 모두 비치명
        print(f"warn: paper 캐시 무효화 실패({type(e).__name__}) — 발행은 계속합니다")


async def seed_all(
    db: AsyncSession,
    fixtures: dict[str, Any] | None = None,
    *,
    paper_cache_invalidator: PaperCacheInvalidator | None = None,
    profile: str = "dev",
) -> dict[str, Any]:
    """profile="dev"는 데모 계정까지, "production"은 콘텐츠와 시스템 계정만 적재한다."""
    fixtures = fixtures or load_fixtures()
    if profile == "production":
        # 운영 DB에 데모 계정이 이미 있다면 과거에 dev 시드가 잘못 돌았다는 뜻이다.
        # 비밀번호가 공개된 계정이므로 조용히 지나가지 않고 멈춘다.
        leaked = (
            await db.scalars(
                select(User.email)
                .join(AuthIdentity, AuthIdentity.user_id == User.id)
                .where(
                    User.email.in_([email for email, _ in SEED_USERS]),
                    AuthIdentity.provider == "password",
                )
            )
        ).all()
        if leaked:
            raise RuntimeError(
                "운영 DB에 데모 계정이 있습니다 — 비밀번호가 공개된 계정이라 즉시 제거해야 "
                f"합니다: {sorted(set(leaked))}"
            )
        await seed_system_publisher(db)
    else:
        await seed_users(db)
    await seed_curriculum(db, fixtures["curriculum"])
    for bundle in fixtures["content_lessons"]:
        await seed_content_lesson(db, bundle)
    await seed_news(db, fixtures["news"])
    await seed_assessments(db)  # seed_curriculum 이후(binds_lesson 실존 검증)
    await seed_code_dictionary_overrides(db)
    paper_catalog = fixtures.get("papers")
    if paper_catalog is None:
        paper_catalog = load_paper_content(CONTENT_DIR)
    if not isinstance(paper_catalog, PaperContentCatalog):
        raise RuntimeError("fixtures['papers']는 검증된 PaperContentCatalog여야 합니다")
    if paper_catalog.weekly or paper_catalog.rankings:
        publisher_email = (
            SYSTEM_PUBLISHER_EMAIL if profile == "production" else "admin@ssenbai.dev"
        )
        seed_admin = await db.scalar(select(User).where(User.email == publisher_email))
        if seed_admin is None:
            raise RuntimeError(
                f"Paper content importer reviewer/publisher 계정이 없습니다: {publisher_email}"
            )
        await import_paper_content(
            db,
            paper_catalog,
            seed_admin.id,
            cache_invalidator=paper_cache_invalidator or _invalidate_papers_cache,
        )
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
    NewsDoc.model_validate(news_doc)
    diffs += deep_diff(news_doc, public_news_doc(fixtures["news"]), "news")

    diffs += await verify_implementation_invariant(db)
    return diffs


async def verify_implementation_invariant(db: AsyncSession) -> list[str]:
    """계약 §2.4 불변식 — 같은 (cell_id, stack)의 모든 행이 동일한 role·position·archived.

    별도 `cell_implementations` 테이블을 두지 않은 대가로 이 불변식을 시드가 단언한다.
    """
    diffs: list[str] = []
    seen: dict[tuple[Any, str], tuple[str, int, bool]] = {}
    for row in await db.scalars(select(CellVariant)):
        key = (row.cell_id, row.stack)
        meta = (row.role, row.position, bool(row.archived))
        if key in seen and seen[key] != meta:
            diffs.append(f"implementation invariant: {key} — {seen[key]} != {meta}")
        seen[key] = meta
    return diffs


def _resolve_profile(argv: list[str]) -> str:
    parser = argparse.ArgumentParser(description="SsenbAI 시드 — 콘텐츠 적재(멱등)")
    parser.add_argument(
        "--profile",
        choices=("dev", "production"),
        default="dev",
        help=(
            "dev: 데모 계정(learner/instructor/admin)까지 적재. "
            "production: 콘텐츠 + 로그인 불가한 시스템 계정만 적재."
        ),
    )
    return parser.parse_args(argv).profile


def _guard_profile(profile: str) -> None:
    """프로파일과 대상 DB가 어긋나면 멈춘다.

    가장 위험한 사고는 로컬에서 쓰던 명령을 그대로 운영 DB에 대고 실행해
    비밀번호가 공개된 데모 계정이 프로덕션에 생기는 것이다. 그래서 dev 프로파일은
    로컬 호스트가 아니면 거부한다(반대로 production을 로컬에 돌리는 것은 무해하다).
    """
    host = database_host(get_settings().database_url)
    if profile == "dev" and host not in LOCAL_DB_HOSTS:
        raise SystemExit(
            f"거부: dev 프로파일은 로컬 DB에서만 실행합니다 (대상 host={host!r}).\n"
            "운영 DB라면 `python scripts/seed.py --profile production`을 쓰세요 — "
            "데모 계정을 만들지 않습니다."
        )
    # production 프로파일은 어디서 돌려도 안전하다(데모 계정을 만들지 않는다).
    # 로컬에서 미리 돌려 보는 것을 막지 않는 편이 배포 전 검증에 유리하다.


async def main(argv: list[str] | None = None) -> None:
    profile = _resolve_profile(sys.argv[1:] if argv is None else argv)
    _guard_profile(profile)
    fixtures = load_fixtures()
    async with get_sessionmaker()() as db:
        await seed_all(db, fixtures, profile=profile)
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
            f"seed OK [{profile}] — curriculum tracks="
            f"{len(fixtures['curriculum']['tracks'])}, "
            f"content lessons=[{lessons_summary}], "
            f"news items={len(fixtures['news']['items'])}, "
            f"paper issues={len(fixtures['papers'].weekly)}, "
            f"paper rankings={len(fixtures['papers'].rankings)}, roundtrip deep-diff=0"
        )


if __name__ == "__main__":
    asyncio.run(main())
