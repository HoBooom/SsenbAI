"""테스트 DB 준비 유틸 — 격리 DB 생성 + 스키마 create_all."""

import os

import psycopg
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings

TEST_DB = os.getenv("SSENBAI_TEST_DB", "ssenbai_test")


def _admin_dsn() -> str:
    # postgresql+psycopg://user:pass@host:port/db → 관리 접속은 postgres db로
    url = get_settings().database_url.replace("postgresql+psycopg://", "postgresql://")
    base, _, _ = url.rpartition("/")
    return f"{base}/postgres"


def ensure_test_database() -> str:
    with psycopg.connect(_admin_dsn(), autocommit=True) as conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (TEST_DB,)
        ).fetchone()
        if not exists:
            conn.execute(f'CREATE DATABASE "{TEST_DB}"')
    base, _, _ = get_settings().database_url.rpartition("/")
    return f"{base}/{TEST_DB}"


async def create_schema(engine) -> None:
    from app.core.db import Base
    # env.py와 동일하게 전 도메인 모델 등록
    from app.domains.auth import models  # noqa: F401
    from app.domains.billing import models as _b  # noqa: F401
    from app.domains.classes import models as _c  # noqa: F401
    from app.domains.curriculum import models as _cu  # noqa: F401
    from app.domains.diagnostics import models as _d  # noqa: F401
    from app.domains.ops import models as _o  # noqa: F401
    from app.domains.papers import models as _pa  # noqa: F401
    from app.domains.progress import models as _p  # noqa: F401
    from app.domains.users import models as _u  # noqa: F401

    async with engine.begin() as conn:
        for ext in ("vector", "ltree", "pgcrypto"):
            await conn.execute(text(f"CREATE EXTENSION IF NOT EXISTS {ext}"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


def make_test_engine():
    url = ensure_test_database()
    engine = create_async_engine(url, poolclass=None)
    return engine, async_sessionmaker(engine, expire_on_commit=False)
