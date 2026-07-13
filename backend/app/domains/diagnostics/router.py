"""F-DIAG-001 진단 라우터 (api-spec §8.2) — 익명 허용 + X-Diagnostic-Token.

/events는 prefix 없는 별도 라우터(events_router) — main.py에서 둘 다 등록.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response

from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession, OptionalUser, RedisDep
from app.domains.diagnostics import service
from app.domains.diagnostics.schemas import (
    ClaimIn,
    DiagnosisResultOut,
    DiagnosisSessionOut,
    FunnelEventIn,
    StartSessionIn,
    SubmitAnswersIn,
)
from app.shared import ratelimit
from app.shared.errors import ApiError

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])
events_router = APIRouter(tags=["events"])

DiagToken = Annotated[str | None, Header(alias="X-Diagnostic-Token")]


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
    bank = body.bank if body is not None else "diag-core-v1"
    return await service.start_session(db, user, bank)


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
        [{"item_id": a.item_id, "option_id": a.option_id} for a in body.answers],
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


@events_router.post("/events", status_code=204)
async def record_event(body: FunnelEventIn, db: DbSession, user: OptionalUser):
    await service.record_event(db, user, body)
    return Response(status_code=204)
