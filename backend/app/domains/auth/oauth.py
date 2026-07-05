"""OAuth2 소셜 로그인 provider 레지스트리 (api-spec §1, F-AUTH-002).

google · github · kakao · naver의 authorize/token/userinfo 엔드포인트와
userinfo → (subject, email, name) 정규화를 정의한다.
HTTP 호출은 반드시 get_http_client() 팩토리를 통해서만 —
테스트에서 monkeypatch로 httpx.MockTransport 클라이언트를 주입한다.
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import httpx

from app.core.config import get_settings


class OAuthError(Exception):
    """callback에서 302 `{redirect_uri}#error={code}`로 변환된다."""

    def __init__(self, code: str, message: str = ""):
        self.code = code
        super().__init__(message or code)


def get_http_client() -> httpx.AsyncClient:
    """모듈 레벨 팩토리 — 테스트에서 MockTransport 주입 지점."""
    return httpx.AsyncClient(timeout=10.0)


@dataclass(frozen=True)
class OAuthUserInfo:
    subject: str
    email: str | None
    name: str


def _json_or_fail(res: httpx.Response, code: str) -> Any:
    if res.status_code != 200:
        raise OAuthError(code, f"provider responded {res.status_code}")
    try:
        return res.json()
    except ValueError as e:
        raise OAuthError(code, "invalid json from provider") from e


# ---- provider별 userinfo 페처 ----

async def _userinfo_google(client: httpx.AsyncClient, access_token: str) -> OAuthUserInfo:
    res = await client.get(
        "https://openidconnect.googleapis.com/v1/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    data = _json_or_fail(res, "OAUTH_USERINFO_FAILED")
    if "sub" not in data:
        raise OAuthError("OAUTH_USERINFO_FAILED", "google userinfo missing sub")
    email = data.get("email")
    return OAuthUserInfo(
        subject=str(data["sub"]),
        email=email,
        name=data.get("name") or email or "Google 사용자",
    )


async def _userinfo_github(client: httpx.AsyncClient, access_token: str) -> OAuthUserInfo:
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }
    res = await client.get("https://api.github.com/user", headers=headers)
    data = _json_or_fail(res, "OAUTH_USERINFO_FAILED")
    if "id" not in data:
        raise OAuthError("OAUTH_USERINFO_FAILED", "github user missing id")

    email = data.get("email")
    if not email:  # public email 미설정 → /user/emails에서 primary 조회
        res_emails = await client.get("https://api.github.com/user/emails", headers=headers)
        if res_emails.status_code == 200:
            emails: list[dict] = res_emails.json()
            email = next(
                (e.get("email") for e in emails if e.get("primary")),
                emails[0].get("email") if emails else None,
            )
    return OAuthUserInfo(
        subject=str(data["id"]),
        email=email,
        name=data.get("name") or data.get("login") or "GitHub 사용자",
    )


async def _userinfo_kakao(client: httpx.AsyncClient, access_token: str) -> OAuthUserInfo:
    res = await client.get(
        "https://kapi.kakao.com/v2/user/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    data = _json_or_fail(res, "OAUTH_USERINFO_FAILED")
    if "id" not in data:
        raise OAuthError("OAUTH_USERINFO_FAILED", "kakao user missing id")
    account = data.get("kakao_account") or {}
    profile = account.get("profile") or {}
    return OAuthUserInfo(
        subject=str(data["id"]),
        email=account.get("email"),  # 미동의 시 None → 대체 이메일 처리(service)
        name=profile.get("nickname") or "카카오 사용자",
    )


async def _userinfo_naver(client: httpx.AsyncClient, access_token: str) -> OAuthUserInfo:
    res = await client.get(
        "https://openapi.naver.com/v1/nid/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    data = _json_or_fail(res, "OAUTH_USERINFO_FAILED").get("response") or {}
    if not data.get("id"):
        raise OAuthError("OAUTH_USERINFO_FAILED", "naver response missing id")
    return OAuthUserInfo(
        subject=str(data["id"]),
        email=data.get("email"),
        name=data.get("name") or data.get("nickname") or "네이버 사용자",
    )


UserinfoFetcher = Callable[[httpx.AsyncClient, str], Awaitable[OAuthUserInfo]]

PROVIDERS: dict[str, dict[str, Any]] = {
    "google": {
        "authorize_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "scope": "openid email profile",
        "userinfo": _userinfo_google,
    },
    "github": {
        "authorize_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "scope": "read:user user:email",
        "userinfo": _userinfo_github,
    },
    "kakao": {
        "authorize_url": "https://kauth.kakao.com/oauth/authorize",
        "token_url": "https://kauth.kakao.com/oauth/token",
        "scope": "profile_nickname account_email",
        "userinfo": _userinfo_kakao,
    },
    "naver": {
        "authorize_url": "https://nid.naver.com/oauth2.0/authorize",
        "token_url": "https://nid.naver.com/oauth2.0/token",
        "scope": "",
        "userinfo": _userinfo_naver,
    },
}

PROVIDER_ORDER: tuple[str, ...] = ("google", "github", "kakao", "naver")


def credentials(provider: str) -> tuple[str, str]:
    s = get_settings()
    return (
        getattr(s, f"oauth_{provider}_client_id"),
        getattr(s, f"oauth_{provider}_client_secret"),
    )


def is_enabled(provider: str) -> bool:
    client_id, client_secret = credentials(provider)
    return bool(client_id and client_secret)


def callback_url(provider: str) -> str:
    return f"{get_settings().oauth_redirect_base}/auth/oauth/{provider}/callback"


def build_authorize_url(provider: str, state: str) -> str:
    cfg = PROVIDERS[provider]
    client_id, _ = credentials(provider)
    params = {
        "client_id": client_id,
        "redirect_uri": callback_url(provider),
        "response_type": "code",
        "state": state,
    }
    if cfg["scope"]:
        params["scope"] = cfg["scope"]
    return f"{cfg['authorize_url']}?{urlencode(params)}"


async def fetch_identity(provider: str, code: str) -> OAuthUserInfo:
    """code → access_token 교환 → userinfo 정규화. 실패 시 OAuthError."""
    cfg = PROVIDERS[provider]
    client_id, client_secret = credentials(provider)
    try:
        async with get_http_client() as client:
            res = await client.post(
                cfg["token_url"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uri": callback_url(provider),
                },
                headers={"Accept": "application/json"},  # github는 이 헤더 없으면 form 응답
            )
            token_body = _json_or_fail(res, "OAUTH_EXCHANGE_FAILED")
            access_token = token_body.get("access_token")
            if not access_token:
                raise OAuthError("OAUTH_EXCHANGE_FAILED", "no access_token in token response")

            fetcher: UserinfoFetcher = cfg["userinfo"]
            return await fetcher(client, access_token)
    except httpx.HTTPError as e:  # 네트워크/타임아웃 — 사일런트 실패 금지
        raise OAuthError("OAUTH_EXCHANGE_FAILED", str(e)) from e
