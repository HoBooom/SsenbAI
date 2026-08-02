from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app.core.config import get_settings
from app.core.db import Base

# 모든 도메인 모델을 메타데이터에 등록 (전 테이블 import 필수)
from app.domains.auth import models as _auth_models  # noqa: F401
from app.domains.billing import models as _billing_models  # noqa: F401
from app.domains.classes import models as _classes_models  # noqa: F401
from app.domains.curriculum import models as _curriculum_models  # noqa: F401
from app.domains.diagnostics import models as _diagnostics_models  # noqa: F401
from app.domains.ops import models as _ops_models  # noqa: F401
from app.domains.papers import models as _papers_models  # noqa: F401
from app.domains.progress import models as _progress_models  # noqa: F401
from app.domains.users import models as _users_models  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _sync_url() -> str:
    # 앱은 async(psycopg) URL을 쓰지만 Alembic은 sync로 접속한다 — psycopg3는 동일 드라이버.
    return get_settings().database_url


def run_migrations_offline() -> None:
    context.configure(
        url=_sync_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_sync_url())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
