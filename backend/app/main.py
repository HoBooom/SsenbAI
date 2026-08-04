from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import get_settings
from app.core.db import get_sessionmaker
from app.core.redis import redis_healthy
from app.domains.auth.router import router as auth_router
from app.domains.curriculum.router import router as curriculum_router
from app.domains.diagnostics.router import admin_router as diagnostics_admin_router
from app.domains.diagnostics.router import events_router
from app.domains.diagnostics.router import me_router as diagnostics_me_router
from app.domains.diagnostics.router import router as diagnostics_router
from app.domains.execution_proxy.router import router as validate_router
from app.domains.ops.router import router as admin_router
from app.domains.papers.router import router as papers_router
from app.domains.progress.router import router as progress_router
from app.domains.users.router import router as users_router
from app.shared.errors import api_error_handler, validation_error_handler


def create_app() -> FastAPI:
    settings = get_settings()

    # SSENBAI_ENV=production이면 운영 안전 조건을 부팅 시점에 강제한다.
    # 조용히 뜨는 쪽이 훨씬 위험하다 — 개발 기본 secret_key로 서비스가 살아 있으면
    # 서명 키가 공개된 셈이라 아무나 임의 사용자의 토큰을 만들 수 있다.
    if settings.is_production:
        violations = settings.production_violations()
        if violations:
            raise RuntimeError(
                "프로덕션 설정 점검 실패 — 다음을 환경변수로 바로잡아야 기동됩니다:\n  - "
                + "\n  - ".join(violations)
            )

    app = FastAPI(title="SsenbAI Core API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(HTTPException, api_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)

    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(admin_router)
    app.include_router(curriculum_router)
    app.include_router(progress_router)
    app.include_router(diagnostics_router)
    app.include_router(diagnostics_admin_router)
    app.include_router(diagnostics_me_router)
    app.include_router(events_router)
    app.include_router(validate_router)
    app.include_router(papers_router)

    @app.get("/healthz")
    async def healthz():
        db_ok = True
        try:
            async with get_sessionmaker()() as session:
                await session.execute(text("SELECT 1"))
        except Exception:
            db_ok = False
        return {"status": "ok" if db_ok else "degraded", "db": db_ok, "redis": await redis_healthy()}

    return app


app = create_app()
