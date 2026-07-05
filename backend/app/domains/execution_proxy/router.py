"""F-BLOCK-001 라우터 — POST /notebooks/{notebook_id}/cells/{cell_id}/validate (인증 필수)."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.deps import CurrentUser, DbSession
from app.domains.execution_proxy import service
from app.domains.execution_proxy.schemas import VerifyRequest

router = APIRouter(tags=["validate"])


@router.post("/notebooks/{notebook_id}/cells/{cell_id}/validate")
async def validate_cell(
    notebook_id: str, cell_id: str, body: VerifyRequest, db: DbSession, user: CurrentUser
):
    status_code, data = await service.validate_cell(db, user, notebook_id, cell_id, body)
    return JSONResponse(status_code=status_code, content=data)
