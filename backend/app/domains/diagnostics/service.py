"""F-DIAG-001 진단 서비스 — 세션 생성·일괄 제출(결정론 채점)·결과·claim·퍼널 이벤트.

계약: api-spec §8 · db-schema 0010 · shared-types 진단 타입.
접근 규칙: 소유 user 또는 X-Diagnostic-Token 해시 일치 — 불일치는 404 은닉.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import new_diagnostic_token, verify_diagnostic_token
from app.domains.curriculum.models import Course, Lesson, Track
from app.domains.diagnostics import scoring
from app.domains.diagnostics.models import (
    DiagnosticItem,
    DiagnosticResponse,
    DiagnosticSession,
    FunnelEvent,
)
from app.domains.diagnostics.schemas import FunnelEventIn
from app.domains.ops.models import AuditLog
from app.domains.users.models import User
from app.shared.errors import ApiError

logger = logging.getLogger(__name__)

# 뱅크 레지스트리 — diagnostic_items에 bank 컬럼이 없어(계약 DDL) MVP 단일 뱅크는
# "usage에 diagnostic 포함 + published 문항 전체"로 정의한다(_workspace/backend/notes.md 참조).
KNOWN_BANKS = {"diag-core-v1"}


def _not_found() -> ApiError:
    return ApiError(404, "SESSION_NOT_FOUND", "세션을 찾을 수 없습니다")


def _servable_statuses() -> tuple[str, ...]:
    """콘텐츠 서빙 게이트 — 기본은 published만. 개발 환경에서만
    diag_include_in_review=True(SSENBAI_DIAG_INCLUDE_IN_REVIEW)로 in_review(사람 검수
    대기)까지 허용. 문항 출제와 추천 레슨 후보(학습 가능한 레슨 — 콘텐츠가 시드된
    레슨만, QA 리포트 리스크 4)가 동일 게이트를 공유한다 — draft 스텁 레슨은 항상 제외.
    """
    if get_settings().diag_include_in_review:
        return ("published", "in_review")
    return ("published",)


# ---------- 세션 시작 ----------

async def start_session(
    db: AsyncSession, user: User | None, bank: str
) -> dict[str, Any]:
    if bank not in KNOWN_BANKS:
        raise ApiError(404, "BANK_NOT_FOUND", f"진단 뱅크가 없습니다: {bank}")

    if user is not None:
        blocked = await db.scalar(
            select(DiagnosticSession.id).where(
                DiagnosticSession.user_id == user.id,
                (DiagnosticSession.status == "completed")
                | (DiagnosticSession.claimed_at.is_not(None)),
            )
        )
        if blocked is not None:
            raise ApiError(
                403, "DIAG_LIMIT_REACHED", "무료 진단은 1회입니다 (재진단은 Pro 예정)"
            )

    servable = _servable_statuses()
    items = (
        await db.scalars(
            select(DiagnosticItem)
            .where(
                DiagnosticItem.status.in_(servable),
                DiagnosticItem.usage.contains(["diagnostic"]),
            )
            .order_by(DiagnosticItem.item_key)
        )
    ).all()
    if not items:
        raise ApiError(404, "BANK_NOT_FOUND", f"진단 뱅크에 발행된 문항이 없습니다: {bank}")

    anon_token = anon_hash = None
    if user is None:
        anon_token, anon_hash = new_diagnostic_token()

    session = DiagnosticSession(
        user_id=user.id if user else None,
        anon_token_hash=anon_hash,
        bank_slug=bank,
        item_ids=[str(i.id) for i in items],
        status="active",
    )
    db.add(session)
    await db.commit()

    return {
        "session_id": str(session.id),
        "anon_token": anon_token,  # 비로그인만 1회 발급 — 재조회 불가
        "items": [
            {
                "id": str(i.id),
                "item_key": i.item_key,
                "item_type": i.item_type,
                "difficulty": i.difficulty,
                "stem_md": i.stem_md,
                "stimulus": i.stimulus,
                # 리댁션 — correct·explanation_md는 여기서 절대 미포함
                "options": [
                    {"id": o["id"], "body_md": o["body_md"]} for o in (i.options or [])
                ],
            }
            for i in items
        ],
    }


# ---------- 접근 해석 (404 은닉) ----------

async def _accessible_session(
    db: AsyncSession, sid: UUID, user: User | None, token: str | None
) -> DiagnosticSession:
    session = await db.get(DiagnosticSession, sid)
    if session is None:
        raise _not_found()
    if user is not None and session.user_id == user.id:
        return session
    if token and session.anon_token_hash and verify_diagnostic_token(token, session.anon_token_hash):
        return session
    raise _not_found()


# ---------- 커리큘럼 순서·추천 매핑 ----------

def _normalize_concept(s: str) -> str:
    return s.strip().lower().replace(" ", "-").replace("/", "-")


async def _curriculum_order(db: AsyncSession) -> list[dict[str, Any]]:
    """Track.position → Course.position → Lesson.position 순 정렬 레슨 목록.

    추천 후보 = 학습 가능한 레슨만(_servable_statuses — draft 스텁은 콘텐츠가 없어
    학습자가 빈 레슨으로 이동하는 UX 결함이 된다. QA 리포트 리스크 4).
    """
    rows = (
        await db.execute(
            select(Lesson, Track.track_key)
            .join(Course, Lesson.course_id == Course.id)
            .join(Track, Lesson.track_id == Track.id)
            .where(
                Lesson.status.in_(_servable_statuses()),
                Lesson.deleted_at.is_(None),
            )
            .order_by(Track.position, Course.position, Lesson.position)
        )
    ).all()
    return [
        {
            "lesson_id": lesson.lesson_id,
            "title": lesson.title,
            "track": track_key,
            "level": lesson.level,
            "key_concepts": lesson.key_concepts or [],
        }
        for lesson, track_key in rows
    ]


def _resolve_lesson(
    item: DiagnosticItem, ordered: list[dict[str, Any]], by_key: dict[str, dict[str, Any]]
) -> dict[str, Any] | None:
    """binds_lesson 우선, 부재 시 concept_tags↔lessons.key_concepts 매칭(커리큘럼 순서 최선두)."""
    if item.binds_lesson and item.binds_lesson in by_key:
        return by_key[item.binds_lesson]
    tags = [t for t in (item.concept_tags or []) if isinstance(t, str)]
    for entry in ordered:
        kcs = {_normalize_concept(k) for k in entry["key_concepts"]}
        for tag in tags:
            track, _, slug = tag.partition(".")
            if entry["track"] == track and _normalize_concept(slug) in kcs:
                return entry
    return None


# ---------- 일괄 제출·채점 ----------

async def submit_answers(
    db: AsyncSession,
    sid: UUID,
    user: User | None,
    token: str | None,
    answers: list[dict[str, str]],
) -> dict[str, Any]:
    session = await _accessible_session(db, sid, user, token)
    if session.status == "completed":
        raise ApiError(409, "SESSION_ALREADY_COMPLETED", "이미 완료된 세션입니다")

    answer_map = {a["item_id"]: a["option_id"] for a in answers}
    if len(answer_map) != len(answers):  # 중복 item_id
        raise ApiError(422, "ANSWERS_INVALID", "중복 item_id가 있습니다")
    if set(answer_map) != set(session.item_ids):  # 누락/미존재
        raise ApiError(422, "ANSWERS_INVALID", "전 문항을 정확히 1회씩 제출해야 합니다")

    rows = (
        await db.scalars(
            select(DiagnosticItem).where(
                DiagnosticItem.id.in_([UUID(i) for i in session.item_ids])
            )
        )
    ).all()
    by_id = {str(i.id): i for i in rows}
    items = [by_id[i] for i in session.item_ids]  # 출제 순서 재현

    for item in items:  # 미존재 option_id → 422
        option_ids = {o["id"] for o in (item.options or [])}
        if answer_map[str(item.id)] not in option_ids:
            raise ApiError(422, "ANSWERS_INVALID", f"미존재 option_id: {item.item_key}")

    core = scoring.score_session(
        [
            {
                "id": str(i.id),
                "item_key": i.item_key,
                "item_type": i.item_type,
                "stem_md": i.stem_md,
                "options": i.options,
                "explanation_md": i.explanation_md,
                "concept_tags": i.concept_tags,
                "gap_tag": i.gap_tag,
            }
            for i in items
        ],
        answer_map,
    )

    # 추천 매핑 — review[].recommended_lesson + recommended_start(오답 중 커리큘럼 최선두)
    ordered = await _curriculum_order(db)
    by_key = {e["lesson_id"]: e for e in ordered}
    order_index = {e["lesson_id"]: idx for idx, e in enumerate(ordered)}

    wrong_candidates: list[dict[str, Any]] = []
    for entry, item in zip(core["review"], items):
        resolved = _resolve_lesson(item, ordered, by_key)
        entry["recommended_lesson"] = (
            {"lesson_id": resolved["lesson_id"], "title": resolved["title"]} if resolved else None
        )
        if not entry["correct"] and resolved is not None:
            wrong_candidates.append(resolved)

    recommended_start = None
    if wrong_candidates:
        first = min(wrong_candidates, key=lambda e: order_index[e["lesson_id"]])
        recommended_start = {
            "lesson_id": first["lesson_id"],
            "title": first["title"],
            "track": first["track"],
            "level": first["level"],
        }

    now = datetime.now(UTC)
    result = {
        **core,
        "recommended_start": recommended_start,
        "claimed": session.user_id is not None,
        "completed_at": now.isoformat().replace("+00:00", "Z"),
    }

    for entry in core["review"]:
        db.add(
            DiagnosticResponse(
                session_id=session.id,
                item_id=UUID(entry["item_id"]),
                chosen_option_id=answer_map[entry["item_id"]],
                is_correct=entry["correct"],
            )
        )
    session.status = "completed"
    session.completed_at = now
    session.result = result
    await db.commit()
    return result


# ---------- 결과 조회 ----------

async def get_result(
    db: AsyncSession, sid: UUID, user: User | None, token: str | None
) -> dict[str, Any]:
    session = await _accessible_session(db, sid, user, token)
    if session.status != "completed" or session.result is None:
        raise ApiError(409, "SESSION_NOT_COMPLETED", "아직 완료되지 않은 세션입니다")
    # claimed는 세션 현재 상태 기준(저장 시점 값 아님 — claim 후 정합)
    return {**session.result, "claimed": session.user_id is not None}


# ---------- claim (가입 귀속) ----------

async def claim_session(
    db: AsyncSession, sid: UUID, user: User, anon_token: str
) -> dict[str, Any]:
    session = await db.get(DiagnosticSession, sid)
    if session is None:
        raise _not_found()

    existing = await db.scalar(
        select(DiagnosticSession.id).where(DiagnosticSession.user_id == user.id)
    )
    if existing is not None:
        raise ApiError(409, "DIAG_ALREADY_CLAIMED", "이미 진단 세션을 보유하고 있습니다")

    if not session.anon_token_hash or not verify_diagnostic_token(
        anon_token, session.anon_token_hash
    ):
        raise _not_found()  # 해시 불일치·무효화된 토큰 — 존재 은닉

    if session.status != "completed" or session.result is None:
        raise ApiError(409, "SESSION_NOT_COMPLETED", "완료된 세션만 귀속할 수 있습니다")

    session.user_id = user.id
    session.claimed_at = datetime.now(UTC)
    session.anon_token_hash = None  # 익명 토큰 무효화
    await db.commit()
    return {**session.result, "claimed": True}


# ---------- 관리 콘솔: 문항 검수·발행 (F-CONTENT-001 슬라이스 — api-spec §8.6) ----------

# content-pipeline 상태머신(§1) — 전진: draft→in_review→approved→published,
# 반려: in_review|approved→draft, 회수: published→draft. 그 외 전이는 409.
STATUS_TRANSITIONS: dict[str, frozenset[str]] = {
    "draft": frozenset({"in_review"}),
    "in_review": frozenset({"approved", "draft"}),
    "approved": frozenset({"published", "draft"}),
    "published": frozenset({"draft"}),
}

# git dual-write 대상은 정본 뱅크 파일 하나뿐 — draft-parts/ 등 병렬 저작 파일은
# 절대 건드리지 않는다(해당 id가 정본에 없으면 스킵 + 경고 로그).
_DUAL_WRITE_BANK_FILENAME = "diag-core-v1.json"


def _bank_file_path() -> Path:
    return Path(get_settings().content_dir) / "assessments" / _DUAL_WRITE_BANK_FILENAME


def _source_file_for_item(item_key: str) -> tuple[Path, dict[str, Any]] | None:
    """문항이 실려 있는 저작 파일과 그 문서를 찾는다.

    문항은 두 경로에 산다 — 진단 뱅크(`assessments/*.json`)와 레슨 퀴즈
    (`{track}/{slug}/assessment.json`, F-QUIZ-001 계약 §3). 진단 뱅크를 먼저 보고,
    없으면 레슨 퀴즈 파일을 훑는다. 어느 쪽에도 없으면 None(저작 진행 중일 수 있다).
    """
    content_dir = Path(get_settings().content_dir)
    candidates = [_bank_file_path(), *sorted(content_dir.glob("*/*/assessment.json"))]
    for path in candidates:
        if not path.is_file():
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        if any(
            isinstance(i, dict) and i.get("id") == item_key for i in doc.get("items", [])
        ):
            return path, doc
    return None


def _dual_write_item_status(item_key: str, status: str) -> None:
    """저작 파일의 해당 id status 동기 갱신(원자적 재작성, 최소 diff).

    json.load는 삽입 순서를 보존하고 저작 파일은 dumps(indent=2, ensure_ascii=False)
    직렬화와 바이트 왕복이 확인돼(2026-07-13 실측) status 값 한 줄만 diff가 난다.
    파일/항목 부재는 경고 후 스킵 — 저작 진행 중(draft-parts) 문항일 수 있다.
    """
    found = _source_file_for_item(item_key)
    if found is None:
        logger.warning(
            "diag dual-write 스킵: 저작 파일에서 항목을 찾지 못함 (item=%s — 병렬 저작분일 수 있음)",
            item_key,
        )
        return
    path, doc = found
    target = next(
        (i for i in doc.get("items", []) if isinstance(i, dict) and i.get("id") == item_key),
        None,
    )
    if target is None:  # _source_file_for_item이 보장하지만 방어적으로 둔다
        logger.warning("diag dual-write 스킵: %s에 항목 없음 (item=%s)", path.name, item_key)
        return
    target["status"] = status
    payload = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".diag-bank-", suffix=".json.tmp")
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


def _admin_item_out(item: DiagnosticItem) -> dict[str, Any]:
    """관리자 뷰 직렬화 — correct·explanation_md 포함(리댁션 스키마와 별도)."""
    return {
        "id": str(item.id),
        "item_key": item.item_key,
        "item_type": item.item_type,
        "difficulty": item.difficulty,
        "status": item.status,
        "usage": item.usage,
        "concept_tags": item.concept_tags,
        "gap_tag": item.gap_tag,
        "binds_lesson": item.binds_lesson,
        "bound_section": item.bound_section,
        "stem_md": item.stem_md,
        "stimulus": item.stimulus,
        "answer_format": item.answer_format,
        "options": item.options or [],
        "explanation_md": item.explanation_md,
        "hint_md": item.hint_md,
        "viz_ref": item.viz_ref,
        "content_version": item.content_version,
        "updated_at": item.updated_at.isoformat().replace("+00:00", "Z"),
    }


def _escape_like(q: str) -> str:
    return q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


async def admin_list_items(
    db: AsyncSession,
    status: str | None = None,
    item_type: str | None = None,
    q: str | None = None,
    usage: str | None = None,
    binds_lesson: str | None = None,
) -> dict[str, Any]:
    """GET /admin/diagnostics/items — 상태 무관 전체(검수 큐), item_key 오름차순.

    진단 뱅크와 레슨 퀴즈가 같은 큐를 쓴다(F-QUIZ-001 계약 §5) — `usage`로 갈라 본다.
    """
    stmt = select(DiagnosticItem).order_by(DiagnosticItem.item_key)
    if status is not None:
        stmt = stmt.where(DiagnosticItem.status == status)
    if item_type is not None:
        stmt = stmt.where(DiagnosticItem.item_type == item_type)
    if usage is not None:
        stmt = stmt.where(DiagnosticItem.usage.contains([usage]))
    if binds_lesson is not None:
        stmt = stmt.where(DiagnosticItem.binds_lesson == binds_lesson)
    if q:
        stmt = stmt.where(DiagnosticItem.stem_md.ilike(f"%{_escape_like(q)}%", escape="\\"))
    items = (await db.scalars(stmt)).all()
    return {"items": [_admin_item_out(i) for i in items]}


# ---- 레슨 퀴즈 (F-QUIZ-001 — 계약 §5) ----

async def lesson_quiz(db: AsyncSession, lesson_id: str) -> dict[str, Any]:
    """GET /lessons/{lesson_id}/quiz — 발행된 섹션 문항을 섹션별로 묶어 돌려준다.

    `published`만 나간다 — 검수 통과분만 학습자에게 보인다는 것이 확정 사양이다.
    문항이 없으면 빈 `sections`(404 아님) — 프론트는 이걸 "버튼 미표시"로 읽는다.
    """
    stmt = (
        select(DiagnosticItem)
        .where(
            DiagnosticItem.binds_lesson == lesson_id,
            DiagnosticItem.status == "published",
            DiagnosticItem.usage.contains(["lesson_quiz"]),
            DiagnosticItem.bound_section.is_not(None),
        )
        .order_by(DiagnosticItem.item_key)
    )
    sections: dict[str, list[dict[str, Any]]] = {}
    for item in (await db.scalars(stmt)).all():
        sections.setdefault(item.bound_section, []).append(
            {
                "item_key": item.item_key,
                "item_type": item.item_type,
                "difficulty": item.difficulty,
                "answer_format": item.answer_format,
                "concept_tags": item.concept_tags,
                "stem_md": item.stem_md,
                "stimulus": item.stimulus,
                "options": item.options or [],
                "explanation_md": item.explanation_md,
                "hint_md": item.hint_md,
                "viz_ref": item.viz_ref,
            }
        )
    return {"schema_version": "lesson-quiz.v1", "lesson_id": lesson_id, "sections": sections}


async def admin_update_item_status(
    db: AsyncSession, item_key: str, new_status: str, user: User
) -> dict[str, Any]:
    """PUT /admin/diagnostics/items/{item_key}/status — 전이 가드 + git dual-write + 감사."""
    item = await db.scalar(select(DiagnosticItem).where(DiagnosticItem.item_key == item_key))
    if item is None:
        raise ApiError(404, "ITEM_NOT_FOUND", f"진단 문항을 찾을 수 없습니다: {item_key}")

    if new_status not in STATUS_TRANSITIONS.get(item.status, frozenset()):
        raise ApiError(
            409,
            "INVALID_STATUS_TRANSITION",
            f"'{item.status}' → '{new_status}' 전이는 허용되지 않습니다",
            detail={"from": item.status, "to": new_status},
        )

    previous = item.status
    item.status = new_status
    await db.flush()

    # git dual-write — 파일/항목 부재는 내부에서 스킵+경고, 쓰기 실패는 저장 취소(507)
    try:
        _dual_write_item_status(item_key, new_status)
    except Exception as e:  # noqa: BLE001
        await db.rollback()
        raise ApiError(
            507,
            "CONTENT_EXPORT_FAILED",
            "뱅크 파일 내보내기에 실패해 상태 변경을 취소했습니다.",
            detail={"reason": str(e)},
        ) from e

    db.add(
        AuditLog(
            actor_id=user.id,
            action="diagnostic_item.status_changed",
            resource=f"diagnostic-item:{item_key}",
            detail={"from": previous, "to": new_status},
        )
    )
    await db.commit()
    return {"item_key": item_key, "status": new_status}


# ---------- 퍼널 이벤트 ----------

async def record_event(db: AsyncSession, user: User | None, body: FunnelEventIn) -> None:
    db.add(
        FunnelEvent(
            event_type=body.event_type,
            user_id=user.id if user else None,  # 인증 시 자동 귀속
            anon_id=body.anon_id,
            session_id=body.session_id,
            properties=body.properties,
        )
    )
    await db.commit()
