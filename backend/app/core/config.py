from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 리포 루트/_workspace/content 기본값 (config.py = backend/app/core/config.py)
_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_CONTENT_DIR = str(_REPO_ROOT / "_workspace" / "content")


DEV_SECRET_KEY = "dev-only-secret-change-me"
DEV_SEED_PASSWORD = "ssenbai-dev"

#: 로컬로 간주하는 DB 호스트 — 프로덕션 가드와 시드 프로파일 가드가 공유한다.
LOCAL_DB_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "db", "postgres"})


def database_host(url: str) -> str:
    """SQLAlchemy URL에서 호스트만 뽑는다(자격증명·드라이버 표기 무시)."""
    from urllib.parse import urlsplit

    # "postgresql+psycopg://" 같은 드라이버 표기는 urlsplit이 다루지 못하므로 scheme을 정규화.
    _, _, rest = url.partition("://")
    return (urlsplit(f"//{rest}").hostname or "").lower()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SSENBAI_", extra="ignore")

    #: "production"이면 부팅 시 운영 안전 조건을 강제한다(SSENBAI_ENV).
    env: str = "development"

    database_url: str = "postgresql+psycopg://ssenbai:ssenbai@localhost:5433/ssenbai"
    redis_url: str = "redis://localhost:6379/0"
    engine_url: str = "http://localhost:8100"

    secret_key: str = DEV_SECRET_KEY
    access_token_minutes: int = 15
    refresh_token_days: int = 14

    cors_origins: list[str] = ["http://localhost:3000"]
    seed_password: str = DEV_SEED_PASSWORD

    @property
    def is_production(self) -> bool:
        return self.env.strip().lower() in {"production", "prod"}

    def production_violations(self) -> list[str]:
        """운영으로 올리면 안 되는 설정 목록. 빈 리스트면 통과.

        기본값이 그대로 남는 것이 가장 위험하다 — 특히 secret_key는 JWT 서명 키라,
        공개된 기본값으로 뜨면 누구나 임의 사용자의 토큰을 위조할 수 있다.
        """
        bad: list[str] = []
        if self.secret_key == DEV_SECRET_KEY:
            bad.append("SSENBAI_SECRET_KEY가 개발 기본값입니다 — JWT 서명 키가 공개 상태입니다")
        if len(self.secret_key) < 32:
            bad.append("SSENBAI_SECRET_KEY가 32자 미만입니다")
        if database_host(self.database_url) in LOCAL_DB_HOSTS:
            bad.append("SSENBAI_DATABASE_URL이 로컬 DB를 가리킵니다")
        local_origins = [o for o in self.cors_origins if "localhost" in o or "127.0.0.1" in o]
        if local_origins:
            bad.append(f"SSENBAI_CORS_ORIGINS에 로컬 오리진이 있습니다: {local_origins}")
        if self.diag_include_in_review:
            bad.append("SSENBAI_DIAG_INCLUDE_IN_REVIEW=true — 미발행 문항이 출제됩니다")
        if self.paper_include_in_review:
            bad.append("SSENBAI_PAPER_INCLUDE_IN_REVIEW=true — 미발행 논문이 노출됩니다")
        return bad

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
