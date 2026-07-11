"""F-LEARN-001 진도 라우터 (api-spec.md §4) — 🔒 인증 필수."""

from fastapi import APIRouter, Response

from app.core.deps import CurrentUser, DbSession
from app.domains.progress import service
from app.domains.progress.schemas import ProgressDoc, ProgressUpdate, SectionProgressUpdate

router = APIRouter(tags=["progress"])


@router.get("/me/progress", response_model=ProgressDoc)
async def get_my_progress(db: DbSession, user: CurrentUser):
    return await service.get_progress_doc(db, user)


@router.put("/me/progress", status_code=204)
async def put_my_progress(
    body: ProgressUpdate | SectionProgressUpdate, db: DbSession, user: CurrentUser
):
    # body 유니온 — 필드 조합으로 판별(cell_id 유무): 셀 갱신 vs 섹션 갱신(api-spec §4)
    if isinstance(body, SectionProgressUpdate):
        await service.record_section_progress(db, user, body)
    else:
        await service.record_progress(db, user, body)
    return Response(status_code=204)
