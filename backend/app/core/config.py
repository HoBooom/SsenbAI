from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 리포 루트/_workspace/content 기본값 (config.py = backend/app/core/config.py)
_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_CONTENT_DIR = str(_REPO_ROOT / "_workspace" / "content")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SSENBAI_", extra="ignore")

    database_url: str = "postgresql+psycopg://ssenbai:ssenbai@localhost:5433/ssenbai"
    redis_url: str = "redis://localhost:6379/0"
    engine_url: str = "http://localhost:8100"

    secret_key: str = "dev-only-secret-change-me"
    access_token_minutes: int = 15
    refresh_token_days: int = 14

    cors_origins: list[str] = ["http://localhost:3000"]
    seed_password: str = "ssenbai-dev"

    # F-CONTENT-001 인라인 편집 git dual-write 대상 루트(env SSENBAI_CONTENT_DIR로 재정의)
    content_dir: str = _DEFAULT_CONTENT_DIR

    login_rate_limit: int = 10          # attempts
    login_rate_window_sec: int = 60

    # F-DIAG-001 익명 진단 세션 시작 IP 레이트리밋 (api-spec §8.2)
    diag_rate_limit: int = 5            # sessions
    diag_rate_window_sec: int = 3600
    # F-DIAG-001 서빙 게이트 — True면 in_review 문항도 출제(개발 전용,
    # SSENBAI_DIAG_INCLUDE_IN_REVIEW=true). 기본 False = published만(프로덕션 발행 게이트).
    diag_include_in_review: bool = False

    # F-PAPER-001 로컬 검수 서버용. 기본 False에서는 공개 계약대로 published만
    # 반환하고, True일 때만 in_review/approved 스냅샷을 동일 DB read path로 미리 본다.
    paper_include_in_review: bool = False

    # OAuth2 소셜 로그인 (api-spec §1) — SSENBAI_OAUTH_{PROVIDER}_CLIENT_ID/SECRET
    oauth_google_client_id: str = ""
    oauth_google_client_secret: str = ""
    oauth_github_client_id: str = ""
    oauth_github_client_secret: str = ""
    oauth_kakao_client_id: str = ""
    oauth_kakao_client_secret: str = ""
    oauth_naver_client_id: str = ""
    oauth_naver_client_secret: str = ""
    oauth_redirect_base: str = "http://localhost:8000"  # provider 콜백의 베이스 URL


@lru_cache
def get_settings() -> Settings:
    return Settings()
