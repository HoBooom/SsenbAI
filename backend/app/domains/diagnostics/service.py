"""F-DIAG-001 진단 서비스 — 세션 생성·일괄 제출(결정론 채점)·결과·claim·퍼널 이벤트.

계약: api-spec §8 · db-schema 0010 · shared-types 진단 타입.
접근 규칙: 소유 user 또는 X-Diagnostic-Token 해시 일치 — 불일치는 404 은닉.
"""

from __future__ import annotations

from datetime import UTC, datetime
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
from app.domains.users.models import User
from app.shared.errors import ApiError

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
