"""F-DIAG-001·F-DIAG-002 진단 서비스 — 세션 생성·일괄 제출(결정론 채점)·결과·claim·퍼널 이벤트.

계약: api-spec §8·§8.7 · db-schema 0010·0023 · shared-types 진단 타입.
접근 규칙: 소유 user 또는 X-Diagnostic-Token 해시 일치 — 불일치는 404 은닉.
출제는 과목 풀에서 모드별 랜덤(§8.7.2), 결과는 규칙 기반(LLM 0), 오답 해설·로드맵은
비귀속 세션에서 서버가 지운다(§8.7.4).
"""

from __future__ import annotations

import json
import logging
import os
import random
import tempfile
from collections import defaultdict, deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import new_diagnostic_token, verify_diagnostic_token
from app.domains.curriculum.models import Course, Lesson, Track
from app.domains.diagnostics import scoring
from app.domains.diagnostics import subjects as subject_registry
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

# [F-DIAG-002] 뱅크 개념은 과목(subject) 풀로 대체됐다 — api-spec §8.7.1·subjects.py.
# bank_slug 컬럼에는 scope를 그대로 적어 과거 데이터와 형태를 맞춘다.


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


# ---------- 출제 풀·표집 (F-DIAG-002 §8.7.2) ----------

class PoolRow(NamedTuple):
    """표집에 필요한 최소 정보 — 문항 본문은 뽑힌 뒤에 따로 읽는다(풀이 900건대다)."""

    id: str
    subject: str
    item_type: str
    binds_lesson: str | None
    concept_tags: list[str]

    @property
    def lesson_key(self) -> str:
        """장 단위 묶음 키 — 레슨이 없는 과목은 개념 태그로 가른다."""
        return self.binds_lesson or (self.concept_tags[0] if self.concept_tags else self.subject)


async def _pool_rows(db: AsyncSession) -> list[PoolRow]:
    """출제 후보 목록.

    `usage`는 거르지 않는다 — 레슨 점검 문항과 진단 뱅크가 하나의 풀이다(§8.7.2).
    """
    rows = (
        await db.execute(
            select(
                DiagnosticItem.id,
                DiagnosticItem.subject,
                DiagnosticItem.item_type,
                DiagnosticItem.binds_lesson,
                DiagnosticItem.concept_tags,
            ).where(
                DiagnosticItem.status.in_(_servable_statuses()),
                DiagnosticItem.subject.in_(subject_registry.SUBJECT_KEYS),
                DiagnosticItem.answer_format.in_(subject_registry.POOL_FORMATS),
            )
        )
    ).all()
    return [PoolRow(str(r[0]), r[1], r[2], r[3], r[4] or []) for r in rows]


def _allocate(length: int, sizes: dict[str, int]) -> dict[str, int]:
    """전체 진단의 과목별 몫 — 균등 분할 후 나머지는 풀이 큰 과목부터(§8.7.2).

    몫이 실제 풀보다 크면 그 부족분을 여유 있는 과목에 되돌려, 총 문항 수를 지킨다.
    """
    subs = [k for k in subject_registry.SUBJECT_KEYS if sizes.get(k, 0) > 0]
    if not subs:
        return {}
    base, rem = divmod(length, len(subs))
    quota = {k: base for k in subs}
    for k in sorted(subs, key=lambda k: -sizes[k])[:rem]:
        quota[k] += 1

    deficit = 0
    for k in subs:
        if quota[k] > sizes[k]:
            deficit += quota[k] - sizes[k]
            quota[k] = sizes[k]
    while deficit > 0:
        room = [k for k in subs if quota[k] < sizes[k]]
        if not room:
            break  # 풀 총합이 length에 못 미친다 — 있는 만큼만 출제
        for k in sorted(room, key=lambda k: -(sizes[k] - quota[k])):
            quota[k] += 1
            deficit -= 1
            if deficit == 0:
                break
    return {k: v for k, v in quota.items() if v > 0}


def _round_robin(buckets: list[deque[Any]], n: int) -> list[Any]:
    """비어 있지 않은 통을 순서대로 한 개씩 돌아가며 뽑는다 — 큰 통이 독식하지 않는다."""
    live = [b for b in buckets if b]
    random.shuffle(live)
    picked: list[Any] = []
    while len(picked) < n and live:
        for bucket in list(live):
            if not bucket:
                live.remove(bucket)
                continue
            picked.append(bucket.popleft())
            if len(picked) == n:
                return picked
    return picked


def _sample_stratified(rows: list[PoolRow], n: int) -> list[str]:
    """2단 층화 표집 — **유형(item_type)을 먼저** 고루 나누고, 유형 안에서 장을 고루 나눈다.

    장 층화만 하면 풀 구성이 그대로 유형 분포가 된다. ml은 개념 확인이 257개인데
    수학-모델 연결은 4개라, 장만 섞으면 개념 문항만 잔뜩 나오고 코드·프롬프트는
    거의 안 나온다(2026-08-05 사용자 지적). 그래서 유형별 통을 만들어 라운드로빈으로
    돌리고, 각 통 안에서 다시 장별 라운드로빈으로 순서를 정한다.

    유형 수보다 뽑을 수가 적으면 일부 유형은 빠진다 — 그건 무작위로 결정된다
    (`_round_robin`이 통 순서를 섞는다).
    """
    by_type: dict[str, list[PoolRow]] = defaultdict(list)
    for row in rows:
        by_type[row.item_type].append(row)

    type_buckets: list[deque[Any]] = []
    for members in by_type.values():
        by_lesson: dict[str, list[PoolRow]] = defaultdict(list)
        for row in members:
            by_lesson[row.lesson_key].append(row)
        lesson_buckets = [deque(random.sample(v, len(v))) for v in by_lesson.values()]
        # 유형 통 안의 순서 = 장이 번갈아 나오는 순서
        type_buckets.append(deque(_round_robin(lesson_buckets, len(members))))

    return [row.id for row in _round_robin(type_buckets, n)]


# ---------- 블록 배치 문항 리댁션 (§8.7.7) ----------

# 마스킹 토큰 — 코드에 절대 나타나지 않는 사용자 영역 문자를 쓴다. 프론트는 이 토큰을
# `expected`로 넘겨 빈칸 위치를 찾는다(CodeSkeleton.buildSegments와 같은 순차 스캔).
_SLOT_TOKEN = "{}"


def _leading_ws(s: str) -> str:
    return s[: len(s) - len(s.lstrip(" \t"))]


def _redact_block_placement(bp: dict[str, Any] | None) -> dict[str, Any] | None:
    """정답을 지운 블록 배치 — 세션 문항에 실어도 답이 새지 않는 형태로 만든다.

    실습 캔버스는 `full_solution`에서 정답 문자열을 찾아 빈칸을 그린다. 그 입력을 그대로
    주면 devtools에 정답이 통째로 노출되므로, 서버가 정답 자리를 토큰으로 바꾼
    **마스킹 코드**와 토큰 목록만 내보낸다. 팔레트는 정답 블록과 오답 블록을 합쳐
    **서버가 섞어서** 보낸다 — 배열 순서 자체가 정답 순서를 알려주면 안 된다.
    """
    if not bp:
        return None
    full = bp.get("full_solution") or ""
    slots = bp.get("slots") or []

    masked: list[str] = []
    out_slots: list[dict[str, Any]] = []
    cursor = 0
    for idx, slot in enumerate(slots):
        answer = slot.get("answer") or ""
        token = _leading_ws(answer) + _SLOT_TOKEN.format(idx)
        at = full.find(answer, cursor) if answer else -1
        if at != -1:
            masked.append(full[cursor:at])
            masked.append(token)
            cursor = at + len(answer)
        # 못 찾으면 코드에 자리를 못 만든다 — 프론트도 같은 판정으로 빈 슬롯만 그린다.
        out_slots.append({"id": slot.get("id"), "token": token, "note": slot.get("note")})
    masked.append(full[cursor:])

    blocks = [*(bp.get("block_split") or {}).get("blocks", []), *(bp.get("distractors") or [])]
    return {
        "masked_solution": "".join(masked),
        "slots": out_slots,
        "blocks": random.sample(blocks, len(blocks)),  # 정답 순서 은닉
        "has_distractors": bool(bp.get("distractors")),
    }


def _correct_slot_values(bp: dict[str, Any] | None) -> dict[str, str]:
    return {s.get("id"): s.get("answer") or "" for s in ((bp or {}).get("slots") or [])}


async def _items_by_ids(db: AsyncSession, item_ids: list[str]) -> list[DiagnosticItem]:
    return list(
        (
            await db.scalars(
                select(DiagnosticItem).where(
                    DiagnosticItem.id.in_([UUID(i) for i in item_ids])
                )
            )
        ).all()
    )


# ---------- 세션 시작 ----------

async def start_session(
    db: AsyncSession, user: User | None, scope: str, length: int
) -> dict[str, Any]:
    """모드별 랜덤 출제 세션 생성. 무료 1회 제한은 폐지됐다(§8.7.2 — 전환 지렛대는 §8.7.4 열람 게이트)."""
    if length not in subject_registry.ALLOWED_LENGTHS:
        raise ApiError(
            422,
            "DIAG_LENGTH_INVALID",
            f"문항 수는 {' 또는 '.join(map(str, subject_registry.ALLOWED_LENGTHS))}개만 가능합니다",
        )
    if scope != subject_registry.FULL_SCOPE:
        entry = subject_registry.BY_KEY.get(scope)
        if entry is None or not entry.detail_enabled:
            raise ApiError(
                422, "DIAG_SCOPE_INVALID", f"상세 진단을 제공하지 않는 과목입니다: {scope}"
            )

    pool = await _pool_rows(db)
    by_subject: dict[str, list[PoolRow]] = defaultdict(list)
    for row in pool:
        by_subject[row.subject].append(row)

    if scope == subject_registry.FULL_SCOPE:
        quotas = _allocate(length, {k: len(v) for k, v in by_subject.items()})
    else:
        quotas = {scope: min(length, len(by_subject.get(scope, [])))}

    item_ids: list[str] = []
    for subject, quota in quotas.items():
        item_ids.extend(_sample_stratified(by_subject[subject], quota))
    if not item_ids:
        raise ApiError(404, "DIAG_POOL_EMPTY", "출제할 수 있는 문항이 없습니다")
    random.shuffle(item_ids)  # 과목이 뭉쳐 나오지 않게 최종 순서도 섞는다

    ordered = {str(i.id): i for i in await _items_by_ids(db, item_ids)}
    items = [ordered[i] for i in item_ids if i in ordered]

    anon_token = anon_hash = None
    if user is None:
        anon_token, anon_hash = new_diagnostic_token()

    session = DiagnosticSession(
        user_id=user.id if user else None,
        anon_token_hash=anon_hash,
        bank_slug=scope,
        scope=scope,
        item_count=len(items),
        item_ids=[str(i.id) for i in items],
        status="active",
    )
    db.add(session)
    await db.commit()

    return {
        "session_id": str(session.id),
        "anon_token": anon_token,  # 비로그인만 1회 발급 — 재조회 불가
        "scope": scope,
        "scope_label": subject_registry.scope_label(scope),
        "item_count": len(items),
        "items": [
            {
                "id": str(i.id),
                "item_key": i.item_key,
                "item_type": i.item_type,
                "difficulty": i.difficulty,
                "stem_md": i.stem_md,
                "stimulus": i.stimulus,
                "answer_format": i.answer_format,
                # 리댁션 — correct·explanation_md는 여기서 절대 미포함
                "options": [
                    {"id": o["id"], "body_md": o["body_md"]} for o in (i.options or [])
                ],
                # 블록 배치도 같은 원칙 — 정답 자리는 토큰으로 가려 나간다(§8.7.7)
                "block_placement": (
                    _redact_block_placement(i.block_placement)
                    if i.answer_format == "block_placement"
                    else None
                ),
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
    answers: list[dict[str, Any]],
) -> dict[str, Any]:
    session = await _accessible_session(db, sid, user, token)
    if session.status == "completed":
        raise ApiError(409, "SESSION_ALREADY_COMPLETED", "이미 완료된 세션입니다")

    answer_map = {a["item_id"]: a for a in answers}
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

    for item in items:
        given = answer_map[str(item.id)]
        if item.answer_format == "block_placement":
            # 블록 배치는 슬롯 전부를 채워야 채점한다(§8.7.7)
            values = given.get("slot_values")
            expected_ids = set(_correct_slot_values(item.block_placement))
            if not isinstance(values, dict) or set(values) != expected_ids:
                raise ApiError(
                    422, "ANSWERS_INVALID", f"슬롯 응답이 맞지 않습니다: {item.item_key}"
                )
        elif given.get("option_id") not in {o["id"] for o in (item.options or [])}:
            raise ApiError(422, "ANSWERS_INVALID", f"미존재 option_id: {item.item_key}")

    core = scoring.score_session(
        [
            {
                "id": str(i.id),
                "item_key": i.item_key,
                "item_type": i.item_type,
                "subject": i.subject,
                "binds_lesson": i.binds_lesson,
                "stem_md": i.stem_md,
                "answer_format": i.answer_format,
                "options": i.options,
                "block_placement": i.block_placement,
                "explanation_md": i.explanation_md,
                "concept_tags": i.concept_tags,
                "gap_tag": i.gap_tag,
            }
            for i in items
        ],
        answer_map,
    )

    # 추천 매핑 — review[].recommended_lesson + 로드맵(오답 묶음) + recommended_start
    ordered = await _curriculum_order(db)
    by_key = {e["lesson_id"]: e for e in ordered}
    order_index = {e["lesson_id"]: idx for idx, e in enumerate(ordered)}

    for entry, item in zip(core["review"], items):
        resolved = _resolve_lesson(item, ordered, by_key)
        entry["recommended_lesson"] = (
            {"lesson_id": resolved["lesson_id"], "title": resolved["title"]} if resolved else None
        )

    groups = core.pop("groups")
    _label_groups(groups, by_key)
    strengths, weaknesses = scoring.split_groups(groups)
    roadmap = _build_roadmap(core["review"], items, ordered, by_key, order_index)
    recommended_start = _start_from_roadmap(roadmap, by_key)

    now = datetime.now(UTC)
    scope = session.scope or subject_registry.FULL_SCOPE
    result = {
        **core,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "roadmap": roadmap,
        "recommended_start": recommended_start,
        "scope": scope,
        "scope_label": subject_registry.scope_label(scope),
        "item_count": len(items),
        "claimed": session.user_id is not None,
        "completed_at": now.isoformat().replace("+00:00", "Z"),
    }

    for entry in core["review"]:
        given = answer_map[entry["item_id"]]
        db.add(
            DiagnosticResponse(
                session_id=session.id,
                item_id=UUID(entry["item_id"]),
                # 블록 배치는 고른 보기가 없다 — 응답 분석에는 "blocks"로 남긴다
                # (문항별 오답률은 is_correct로 충분하고, 배치 원본은 result JSONB에 있다).
                chosen_option_id=given.get("option_id") or "blocks",
                is_correct=entry["correct"],
            )
        )
    session.status = "completed"
    session.completed_at = now
    session.result = result  # 저장은 항상 전문 — 잠금은 내보낼 때만 건다
    await db.commit()
    return _apply_lock(result, session.user_id is not None)


# ---------- 로드맵·강약점 (규칙 기반 — LLM 0, api-spec §8.7.3) ----------

def _label_groups(groups: list[dict[str, Any]], by_key: dict[str, dict[str, Any]]) -> None:
    """묶음 라벨 — 레슨이면 그 제목, 아니면 과목명(레슨 미저작 과목)."""
    for g in groups:
        lesson = by_key.get(g["key"])
        g["label"] = lesson["title"] if lesson else subject_registry.label_for(g["subject"])
        g.pop("gap_tags", None)  # 강·약점 카드에는 태그를 싣지 않는다(로드맵이 그 자리)


def _build_roadmap(
    review: list[dict[str, Any]],
    items: list[DiagnosticItem],
    ordered: list[dict[str, Any]],
    by_key: dict[str, dict[str, Any]],
    order_index: dict[str, int],
) -> list[dict[str, Any]]:
    """오답을 학습 단위로 묶어 순서를 매긴다.

    묶음 기준은 추천 레슨(§8.4 규칙 그대로)이고, 매칭되는 학습 가능 레슨이 없는 오답
    (dl·llm·mlops)은 과목 단위 한 덩어리로 둔다 — 프론트가 /curriculum 폴백을 건다.
    정렬은 오답 수 내림차순 → 커리큘럼 순서 오름차순, 최대 5단계.
    """
    buckets: dict[str, dict[str, Any]] = {}
    for entry, item in zip(review, items):
        if entry["correct"]:
            continue
        lesson = entry.get("recommended_lesson")
        key = lesson["lesson_id"] if lesson else (item.subject or "etc")
        bucket = buckets.setdefault(
            key,
            {
                "lesson_id": lesson["lesson_id"] if lesson else None,
                "title": lesson["title"] if lesson else subject_registry.label_for(item.subject or ""),
                "subject": item.subject,
                "wrong_count": 0,
                "gap_tags": [],
            },
        )
        bucket["wrong_count"] += 1
        tag = entry.get("gap_tag")
        if tag and tag not in bucket["gap_tags"]:
            bucket["gap_tags"].append(tag)

    def rank(b: dict[str, Any]) -> tuple[int, int]:
        lid = b["lesson_id"]
        # 레슨이 없는 덩어리는 학습 경로가 없으니 뒤로 민다.
        return (-b["wrong_count"], order_index.get(lid, len(ordered) + 1) if lid else 10**6)

    roadmap: list[dict[str, Any]] = []
    for step, b in enumerate(sorted(buckets.values(), key=rank)[:5], start=1):
        meta = by_key.get(b["lesson_id"] or "")
        tags = b["gap_tags"][:3]
        reason = f"오답 {b['wrong_count']}개가 이 장의 개념에서 나왔습니다"
        if tags:
            reason += " — " + ", ".join(tags)
        if b["lesson_id"] is None:
            reason = (
                f"오답 {b['wrong_count']}개가 이 과목에서 나왔습니다"
                + (" — " + ", ".join(tags) if tags else "")
                + " (학습 콘텐츠 준비 중)"
            )
        roadmap.append(
            {
                "step": step,
                "lesson_id": b["lesson_id"],
                "title": b["title"],
                "track": meta["track"] if meta else None,
                "subject": b["subject"],
                "level": meta["level"] if meta else None,
                "wrong_count": b["wrong_count"],
                "gap_tags": tags,
                "reason": reason,
            }
        )
    return roadmap


def _start_from_roadmap(
    roadmap: list[dict[str, Any]], by_key: dict[str, dict[str, Any]]
) -> dict[str, Any] | None:
    """추천 시작점 = 로드맵에서 실제로 학습할 수 있는 첫 단계(§8.7.3-4)."""
    for step in roadmap:
        meta = by_key.get(step["lesson_id"] or "")
        if meta:
            return {
                "lesson_id": meta["lesson_id"],
                "title": meta["title"],
                "track": meta["track"],
                "level": meta["level"],
            }
    return None


# ---------- 열람 게이트 (§8.7.4 — 서버 리댁션) ----------

def _apply_lock(result: dict[str, Any], claimed: bool) -> dict[str, Any]:
    """비귀속 세션이면 오답 해설·로드맵을 **지우고** 가려진 개수만 알려 준다.

    프론트 블러만으로는 devtools에서 그대로 읽힌다 — 게이트는 서버가 건다.
    맞힌 문항의 해설은 잠금 대상이 아니다(무료로 가져갈 값).
    """
    if claimed:
        return {
            **result,
            "claimed": True,
            "locked": False,
            "locked_fields": [],
            "locked_counts": {"explanations": 0, "roadmap_steps": 0},
        }

    review = []
    hidden = 0
    for entry in result.get("review", []):
        if entry.get("correct"):
            review.append(entry)
            continue
        hidden += 1
        chosen = dict(entry.get("chosen_option") or {})
        chosen.pop("explanation_md", None)
        masked = {k: v for k, v in entry.items() if k not in ("correct_option", "explanation_md")}
        masked["chosen_option"] = chosen
        # 블록 배치의 정답 코드·슬롯 정답도 해설과 같은 급이다 — 내가 어디를 틀렸는지
        # (slot_id·placed·correct)만 남기고 정답 문자열과 완성 코드는 지운다.
        block = entry.get("block_review")
        if block:
            masked["block_review"] = {
                "slots": [
                    {k: v for k, v in slot.items() if k not in ("answer", "note")}
                    for slot in (block.get("slots") or [])
                ],
                "solution": None,
                "static_output": None,
            }
        review.append(masked)

    return {
        **result,
        "review": review,
        "roadmap": [],
        "recommended_start": None,
        "claimed": False,
        "locked": True,
        "locked_fields": [
            "review.wrong.explanation",
            "review.wrong.correct_option",
            "roadmap",
        ],
        "locked_counts": {
            "explanations": hidden,
            "roadmap_steps": len(result.get("roadmap") or []),
        },
    }


# ---------- 결과 조회 ----------

async def get_result(
    db: AsyncSession, sid: UUID, user: User | None, token: str | None
) -> dict[str, Any]:
    session = await _accessible_session(db, sid, user, token)
    if session.status != "completed" or session.result is None:
        raise ApiError(409, "SESSION_NOT_COMPLETED", "아직 완료되지 않은 세션입니다")
    # claimed는 세션 현재 상태 기준(저장 시점 값 아님 — claim 후 정합)
    return _apply_lock(session.result, session.user_id is not None)


# ---------- claim (가입 귀속) ----------

async def claim_session(
    db: AsyncSession, sid: UUID, user: User, anon_token: str
) -> dict[str, Any]:
    """익명 세션을 계정에 귀속 — 이 시점에 §8.7.4 잠금이 풀린다.

    계정당 1세션 제한은 폐지됐다(§8.7.2) — 이력이 쌓이는 것이 정상 동작이다.
    """
    session = await db.get(DiagnosticSession, sid)
    if session is None:
        raise _not_found()

    if session.user_id is not None:
        # 이미 귀속된 세션 — 본인 것이면 그대로 돌려주고(재시도 멱등), 남의 것이면 은닉.
        if session.user_id == user.id and session.result is not None:
            return _apply_lock(session.result, True)
        raise _not_found()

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
    return _apply_lock(session.result, True)


# ---------- 과목 가용성 · 계정 이력 (§8.7.5) ----------

async def subject_availability(db: AsyncSession) -> dict[str, Any]:
    """인트로 화면이 카드·길이 버튼을 켤지 끌지 판단할 근거."""
    rows = (
        await db.execute(
            select(DiagnosticItem.subject, func.count())
            .where(
                DiagnosticItem.status.in_(_servable_statuses()),
                DiagnosticItem.subject.in_(subject_registry.SUBJECT_KEYS),
                DiagnosticItem.answer_format.in_(subject_registry.POOL_FORMATS),
            )
            .group_by(DiagnosticItem.subject)
        )
    ).all()
    counts = {subject: n for subject, n in rows}

    def lengths(available: int) -> list[int]:
        return [n for n in subject_registry.ALLOWED_LENGTHS if available >= n]

    return {
        "subjects": [
            {
                "subject": s.key,
                "label": s.label,
                "detail_enabled": s.detail_enabled,
                "available": counts.get(s.key, 0),
                "lengths": lengths(counts.get(s.key, 0)) if s.detail_enabled else [],
            }
            for s in subject_registry.SUBJECTS
        ],
        "full": {
            "available": sum(counts.values()),
            "lengths": lengths(sum(counts.values())),
        },
    }


async def list_user_diagnoses(db: AsyncSession, user: User) -> dict[str, Any]:
    """GET /me/diagnoses — 완료 세션 최신순. 결과 전문 대신 요약만 싣는다."""
    sessions = (
        await db.scalars(
            select(DiagnosticSession)
            .where(
                DiagnosticSession.user_id == user.id,
                DiagnosticSession.status == "completed",
            )
            .order_by(DiagnosticSession.completed_at.desc())
        )
    ).all()

    items = []
    for s in sessions:
        result = s.result or {}
        scored = [x for x in (result.get("subjects") or []) if x.get("total")]
        weakest = min(scored, key=lambda x: x["pct"]) if scored else None
        scope = s.scope or subject_registry.FULL_SCOPE
        items.append(
            {
                "session_id": str(s.id),
                "scope": scope,
                "scope_label": subject_registry.scope_label(scope),
                "item_count": s.item_count or len(s.item_ids or []),
                "readiness_pct": result.get("readiness_pct", 0),
                "weakest_subject": (
                    {
                        "subject": weakest["subject"],
                        "label": weakest["label"],
                        "pct": weakest["pct"],
                    }
                    if weakest
                    else None
                ),
                "completed_at": (
                    s.completed_at.isoformat().replace("+00:00", "Z")
                    if s.completed_at
                    else None
                ),
            }
        )
    return {"items": items, "total": len(items)}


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
                # 절 점검은 브라우저가 채점한다 — 가리면 답할 수단이 사라진다(schemas 주석).
                "block_placement": (
                    item.block_placement
                    if item.answer_format == "block_placement"
                    else None
                ),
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
