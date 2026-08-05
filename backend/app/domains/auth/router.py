import json
import secrets
from urllib.parse import urlencode, urlsplit

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession, RedisDep
from app.domains.auth import oauth, service
from app.domains.auth.schemas import (
    LoginRequest,
    OnboardingProfile,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.shared import ratelimit
from app.shared.errors import ApiError

router = APIRouter(prefix="/auth", tags=["auth"])

OAUTH_STATE_KEY = "ssenbai:oauth:state:{state}"
OAUTH_STATE_TTL_SEC = 600


@router.post("/login", response_model=TokenPair)
async def login(body: LoginRequest, request: Request, db: DbSession, redis: RedisDep) -> TokenPair:
    settings = get_settings()
    client_ip = request.client.host if request.client else "unknown"
    allowed = await ratelimit.check(
        redis,
        f"login:{client_ip}:{body.email}",
        limit=settings.login_rate_limit,
        window_sec=settings.login_rate_window_sec,
    )
    if not allowed:
        raise ApiError(429, "RATE_LIMITED", "로그인 시도가 너무 많습니다. 잠시 후 다시 시도하세요")
    return await service.login(db, body.email, body.password)


@router.post("/register", response_model=TokenPair, status_code=201)
async def register(
    body: RegisterRequest, request: Request, db: DbSession, redis: RedisDep
) -> TokenPair:
    settings = get_settings()
    client_ip = request.client.host if request.client else "unknown"
    allowed = await ratelimit.check(
        redis,
        f"register:{client_ip}",
        limit=settings.login_rate_limit,
        window_sec=settings.login_rate_window_sec,
    )
    if not allowed:
        raise ApiError(429, "RATE_LIMITED", "가입 시도가 너무 많습니다. 잠시 후 다시 시도하세요")
    # RegisterRequest가 OnboardingProfile을 상속하므로 프로필 필드가 body에 함께 온다.
    return await service.register(
        db,
        body.email,
        body.password,
        body.name,
        OnboardingProfile(
            is_worker=body.is_worker,
            is_university_student=body.is_university_student,
            university=body.university,
            major=body.major,
            academic_year=body.academic_year,
        ),
        body.phone,
        body.marketing_opt_in,
    )


@router.post("/refresh", response_model=TokenPair)
async def refresh(body: RefreshRequest, db: DbSession) -> TokenPair:
    return await service.refresh(db, body.refresh_token)


@router.post("/logout", status_code=204)
async def logout(user: CurrentUser, db: DbSession) -> None:
    await service.logout(db, user)


# ---- OAuth2 소셜 로그인 (api-spec §1, F-AUTH-002) ----

def _require_known_provider(provider: str) -> None:
    if provider not in oauth.PROVIDERS:
        raise ApiError(404, "UNKNOWN_PROVIDER", f"지원하지 않는 provider입니다: {provider}")


def _fragment_redirect(redirect_uri: str, params: dict) -> RedirectResponse:
    return RedirectResponse(f"{redirect_uri}#{urlencode(params)}", status_code=302)


@router.get("/oauth/providers")
async def oauth_providers() -> dict:
    return {
        "items": [
            {"provider": p, "enabled": oauth.is_enabled(p)} for p in oauth.PROVIDER_ORDER
        ]
    }


@router.get("/oauth/{provider}/authorize")
async def oauth_authorize(provider: str, redirect_uri: str, redis: RedisDep) -> RedirectResponse:
    _require_known_provider(provider)

    parts = urlsplit(redirect_uri)
    origin = f"{parts.scheme}://{parts.netloc}"
    if origin not in get_settings().cors_origins:
        raise ApiError(400, "INVALID_REDIRECT", "허용되지 않은 redirect_uri입니다")
    if not oauth.is_enabled(provider):
        raise ApiError(400, "PROVIDER_NOT_CONFIGURED", f"{provider} OAuth가 설정되지 않았습니다")

    state = secrets.token_urlsafe(24)
    await redis.set(
        OAUTH_STATE_KEY.format(state=state),
        json.dumps({"provider": provider, "redirect_uri": redirect_uri}),
        ex=OAUTH_STATE_TTL_SEC,
    )
    return RedirectResponse(oauth.build_authorize_url(provider, state), status_code=302)


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    db: DbSession,
    redis: RedisDep,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    _require_known_provider(provider)

    # state 검증 + 일회 소진. 실패 시 redirect_uri를 모르므로 첫 허용 오리진으로 폴백.
    fallback_uri = get_settings().cors_origins[0]
    key = OAUTH_STATE_KEY.format(state=state) if state else None
    payload_raw = await redis.get(key) if key else None
    if payload_raw is None:
        return _fragment_redirect(fallback_uri, {"error": "INVALID_STATE"})
    await redis.delete(key)

    payload = json.loads(payload_raw)
    redirect_uri = payload["redirect_uri"]
    if payload["provider"] != provider:
        return _fragment_redirect(redirect_uri, {"error": "INVALID_STATE"})
    if error:  # provider가 에러 반환(사용자 거부 등)
        return _fragment_redirect(redirect_uri, {"error": "OAUTH_DENIED"})
    if not code:
        return _fragment_redirect(redirect_uri, {"error": "OAUTH_EXCHANGE_FAILED"})

    try:
        info = await oauth.fetch_identity(provider, code)
        pair = await service.oauth_login(db, provider, info)
    except oauth.OAuthError as e:
        return _fragment_redirect(redirect_uri, {"error": e.code})

    return _fragment_redirect(
        redirect_uri,
        {
            "access_token": pair.access_token,
            "refresh_token": pair.refresh_token,
            "expires_in": pair.expires_in,
        },
    )
