"""F-DIAG-001 진단 라우터 (api-spec §8.2) — 익명 허용 + X-Diagnostic-Token.

/events는 prefix 없는 별도 라우터(events_router), 관리 콘솔 검수·발행은
admin_router(/admin/diagnostics, api-spec §8.6) — main.py에서 셋 다 등록.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response

from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession, OptionalUser, RedisDep
from app.domains.auth.permissions import require_permission
from app.domains.diagnostics import service
from app.domains.diagnostics.schemas import (
    AdminItemListOut,
    AdminStatusUpdateIn,
    AdminStatusUpdateOut,
    AssessmentUsage,
    ClaimIn,
    DiagnosisHistoryOut,
    DiagnosisResultOut,
    DiagnosisSessionOut,
    DiagnosisSubjectsOut,
    DiagnosticItemType,
    FunnelEventIn,
    ItemStatus,
    LessonQuizOut,
    StartSessionIn,
    SubmitAnswersIn,
)
from app.domains.users.models import User
from app.shared import ratelimit
from app.shared.errors import ApiError

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])
events_router = APIRouter(tags=["events"])
# 계정별 진단 이력 — 다른 /me 라우트(users·progress)와 같은 자리에 놓는다(§8.7.5).
me_router = APIRouter(prefix="/me", tags=["diagnostics"])
admin_router = APIRouter(prefix="/admin/diagnostics", tags=["admin"])

DiagToken = Annotated[str | None, Header(alias="X-Diagnostic-Token")]

# 관리 콘솔 검수 권한 — 기존 검수/인라인 편집 가드(content.edit: instructor+)와 동일 체계.
# 발행 전용 상위 권한은 permissions.py에 부재 → published 전이도 동일 권한(notes.md 기록).
ContentEditor = Annotated[User, require_permission("content", "edit")]


@router.post("/sessions", response_model=DiagnosisSessionOut, status_code=201)
async def start_session(
    request: Request,
    db: DbSession,
    redis: RedisDep,
    user: OptionalUser,
    body: StartSessionIn | None = None,
):
    if user is None:  # 익명 세션 시작은 IP 레이트리밋 (api-spec §8.2)
        settings = get_settings()
        client_ip = request.client.host if request.client else "unknown"
        allowed = await ratelimit.check(
            redis,
            f"diag:{client_ip}",
            limit=settings.diag_rate_limit,
            window_sec=settings.diag_rate_window_sec,
        )
        if not allowed:
            raise ApiError(429, "RATE_LIMITED", "진단 시작이 너무 많습니다. 잠시 후 다시 시도하세요")
    scope = body.scope if body is not None else "full"
    length = body.length if body is not None else 15
    return await service.start_session(db, user, scope, length)


@router.get("/subjects", response_model=DiagnosisSubjectsOut)
async def list_subjects(db: DbSession):
    """인트로 화면의 과목 카드·문항 수 버튼 가용성(비인증 — api-spec §8.7.5)."""
    return await service.subject_availability(db)


@router.post("/sessions/{sid}/responses", response_model=DiagnosisResultOut)
async def submit_responses(
    sid: UUID,
    body: SubmitAnswersIn,
    db: DbSession,
    user: OptionalUser,
    x_diagnostic_token: DiagToken = None,
):
    return await service.submit_answers(
        db, sid, user, x_diagnostic_token,
        [
            {"item_id": a.item_id, "option_id": a.option_id, "slot_values": a.slot_values}
            for a in body.answers
        ],
    )


@router.get("/sessions/{sid}/result", response_model=DiagnosisResultOut)
async def get_result(
    sid: UUID,
    db: DbSession,
    user: OptionalUser,
    x_diagnostic_token: DiagToken = None,
):
    return await service.get_result(db, sid, user, x_diagnostic_token)


@router.post("/sessions/{sid}/claim", response_model=DiagnosisResultOut)
async def claim_session(sid: UUID, body: ClaimIn, db: DbSession, user: CurrentUser):
    return await service.claim_session(db, sid, user, body.anon_token)


@me_router.get("/diagnoses", response_model=DiagnosisHistoryOut)
async def list_my_diagnoses(db: DbSession, user: CurrentUser):
    """로그인 계정의 진단 이력(완료 세션 최신순 — api-spec §8.7.5)."""
    return await service.list_user_diagnoses(db, user)


@events_router.post("/events", status_code=204)
async def record_event(body: FunnelEventIn, db: DbSession, user: OptionalUser):
    await service.record_event(db, user, body)
    return Response(status_code=204)


# ---------- 관리 콘솔: 문항 검수·발행 (F-CONTENT-001 슬라이스 — api-spec §8.6) ----------

@admin_router.get("/items", response_model=AdminItemListOut)
async def admin_list_items(
    db: DbSession,
    user: ContentEditor,
    status: ItemStatus | None = None,
    item_type: DiagnosticItemType | None = None,
    q: str | None = None,
    usage: AssessmentUsage | None = None,
    binds_lesson: str | None = None,
):
    """검수 큐 목록 — 상태 무관 전체, correct·해설 포함(관리자 뷰), item_key 오름차순.

    진단 뱅크와 레슨 퀴즈가 한 큐를 공유한다 — `usage`로 갈라 본다(F-QUIZ-001 계약 §5).
    """
    return await service.admin_list_items(
        db, status=status, item_type=item_type, q=q, usage=usage, binds_lesson=binds_lesson
    )


@admin_router.put("/items/{item_key}/status", response_model=AdminStatusUpdateOut)
async def admin_update_item_status(
    item_key: str, body: AdminStatusUpdateIn, db: DbSession, user: ContentEditor
):
    """상태 전이(content-pipeline 상태머신) + diag-core-v1.json git dual-write."""
    return await service.admin_update_item_status(db, item_key, body.status, user)
