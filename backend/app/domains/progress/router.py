"""F-LEARN-001 진도 라우터 (api-spec.md §4) — 🔒 인증 필수."""

from fastapi import APIRouter, Response

from app.core.deps import CurrentUser, DbSession
from app.domains.progress import service
from app.domains.progress.schemas import ProgressDoc, ProgressUpdate

router = APIRouter(tags=["progress"])


@router.get("/me/progress", response_model=ProgressDoc)
async def get_my_progress(db: DbSession, user: CurrentUser):
    return await service.get_progress_doc(db, user)


@router.put("/me/progress", status_code=204)
async def put_my_progress(body: ProgressUpdate, db: DbSession, user: CurrentUser):
    await service.record_progress(db, user, body)
    return Response(status_code=204)
