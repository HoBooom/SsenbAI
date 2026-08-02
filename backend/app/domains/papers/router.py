"""F-PAPER-001 공개 읽기 API."""

from fastapi import APIRouter, Response

from app.core.config import get_settings
from app.core.deps import DbSession
from app.domains.papers import service
from app.domains.papers.schemas import PaperTrendResponse

router = APIRouter(tags=["papers"])


@router.get("/papers", response_model=PaperTrendResponse)
async def get_papers(
    db: DbSession,
    response: Response,
    period: str = "week",
    year: int | None = None,
    month: int | None = None,
    week: int | None = None,
    ranking_version: int | None = None,
    page: int = 1,
    page_size: int | None = None,
) -> PaperTrendResponse:
    query = service.validate_query(
        period=period,
        year=year,
        month=month,
        week=week,
        ranking_version=ranking_version,
        page=page,
        page_size=page_size,
    )
    # 실제 CDN/Next purge provider가 연결되기 전에는 발행 직후 stale 응답을 허용하지 않는다.
    response.headers["Cache-Control"] = "no-store"
    return await service.get_papers(
        db,
        query,
        include_in_review=get_settings().paper_include_in_review,
    )
