"""F-LEARN-001 진도 라우터 (api-spec.md §4) — 🔒 인증 필수."""

from fastapi import APIRouter, Response

from app.core.deps import CurrentUser, DbSession
from app.domains.progress import service
from app.domains.progress.schemas import (
    ProgressDoc,
    ProgressUpdate,
    SectionProgressUpdate,
    SectionQuizUpdate,
)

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


@router.put("/me/progress/quiz", status_code=204)
async def put_my_section_quiz(body: SectionQuizUpdate, db: DbSession, user: CurrentUser):
    """절별 점검 문제 성적(0025) — /me/progress 유니온과 섞지 않는다.

    유니온은 필드 조합으로 판별하는데 성적 본문은 배열 필드를 갖는 세 번째 모양이라,
    같은 경로에 넣으면 판별이 필드 유무에 더 의존하게 되고 나중에 필드가 하나 늘 때
    조용히 다른 분기로 새기 쉽다.
    """
    await service.record_section_quiz(db, user, body)
    return Response(status_code=204)
