"""F-AUTH-002 OAuth2 소셜 로그인 검증 — 모의 provider(MockTransport) + 테스트 DB."""

from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from sqlalchemy import func, select

from app.core.config import get_settings
from app.domains.auth import oauth
from app.domains.auth.models import AuthIdentity
from app.domains.ops.models import AuditLog
from app.domains.users.models import User
from tests.app_fixtures import client, db_session, make_user, test_db  # noqa: F401

pytestmark = pytest.mark.integration

ALLOWED_REDIRECT = "http://localhost:3000/oauth/done"
CRED_FIELDS = [
    f"oauth_{p}_client_{k}"
    for p in ("google", "github", "kakao", "naver")
    for k in ("id", "secret")
]
TOKEN_URLS = {cfg["token_url"] for cfg in oauth.PROVIDERS.values()}


# ---- 픽스처 ----

@pytest.fixture
def no_oauth_env(monkeypatch):
    settings = get_settings()
    for field in CRED_FIELDS:
        monkeypatch.setattr(settings, field, "")


@pytest.fixture
def google_enabled(no_oauth_env, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "oauth_google_client_id", "g-cid")
    monkeypatch.setattr(settings, "oauth_google_client_secret", "g-sec")


@pytest.fixture
def kakao_enabled(no_oauth_env, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "oauth_kakao_client_id", "k-cid")
    monkeypatch.setattr(settings, "oauth_kakao_client_secret", "k-sec")


@pytest.fixture
def github_enabled(no_oauth_env, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "oauth_github_client_id", "gh-cid")
    monkeypatch.setattr(settings, "oauth_github_client_secret", "gh-sec")


# ---- 모의 provider ----

def mock_provider(monkeypatch, responses: dict[str, dict | list], token_json: dict | None = None):
    """responses: {"https://host/path": json_body}. token URL은 access_token을 자동 응답."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = f"{request.url.scheme}://{request.url.host}{request.url.path}"
        if url in TOKEN_URLS:
            return httpx.Response(200, json=token_json or {"access_token": "mock-access-token"})
        if url in responses:
            return httpx.Response(200, json=responses[url])
        return httpx.Response(404, json={"error": "unmocked url", "url": url})

    transport = httpx.MockTransport(handler)
    monkeypatch.setattr(oauth, "get_http_client", lambda: httpx.AsyncClient(transport=transport))


def mock_google(monkeypatch, sub: str, email: str | None, name: str | None = None):
    body = {"sub": sub}
    if email:
        body["email"] = email
    if name:
        body["name"] = name
    mock_provider(monkeypatch, {"https://openidconnect.googleapis.com/v1/userinfo": body})


# ---- 헬퍼 ----

async def start_authorize(client, provider: str = "google", redirect_uri: str = ALLOWED_REDIRECT):
    res = await client.get(f"/auth/oauth/{provider}/authorize", params={"redirect_uri": redirect_uri})
    assert res.status_code == 302, res.text
    location = res.headers["location"]
    state = parse_qs(urlsplit(location).query)["state"][0]
    return location, state


async def do_callback(client, provider: str, state: str, code: str = "mock-code"):
    res = await client.get(
        f"/auth/oauth/{provider}/callback", params={"code": code, "state": state}
    )
    assert res.status_code == 302, res.text
    location = res.headers["location"]
    return location, parse_qs(urlsplit(location).fragment)


async def count_users(db, email: str) -> int:
    return await db.scalar(select(func.count()).select_from(User).where(User.email == email))


# ---- 1. providers 목록 ----

async def test_providers_all_disabled_without_env(client, no_oauth_env):
    res = await client.get("/auth/oauth/providers")
    assert res.status_code == 200
    items = res.json()["items"]
    assert [i["provider"] for i in items] == ["google", "github", "kakao", "naver"]
    assert all(i["enabled"] is False for i in items)


async def test_providers_google_enabled(client, google_enabled):
    res = await client.get("/auth/oauth/providers")
    by_provider = {i["provider"]: i["enabled"] for i in res.json()["items"]}
    assert by_provider == {"google": True, "github": False, "kakao": False, "naver": False}


# ---- 2. authorize ----

async def test_authorize_redirects_to_google(client, google_enabled):
    location, state = await start_authorize(client)
    assert location.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    q = parse_qs(urlsplit(location).query)
    assert q["client_id"] == ["g-cid"]
    assert q["redirect_uri"] == ["http://localhost:8000/auth/oauth/google/callback"]
    assert q["response_type"] == ["code"]
    assert q["scope"] == ["openid email profile"]
    assert q["state"] == [state] and state


async def test_authorize_rejects_unlisted_redirect(client, google_enabled):
    res = await client.get(
        "/auth/oauth/google/authorize", params={"redirect_uri": "https://evil.example.com/cb"}
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "INVALID_REDIRECT"


async def test_authorize_unconfigured_provider_400(client, no_oauth_env):
    res = await client.get(
        "/auth/oauth/kakao/authorize", params={"redirect_uri": ALLOWED_REDIRECT}
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "PROVIDER_NOT_CONFIGURED"


async def test_authorize_unknown_provider_404(client):
    res = await client.get(
        "/auth/oauth/apple/authorize", params={"redirect_uri": ALLOWED_REDIRECT}
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "UNKNOWN_PROVIDER"


# ---- 3. callback 신규 가입 ----

async def test_callback_creates_new_learner(client, db_session, google_enabled, monkeypatch):
    mock_google(monkeypatch, sub="g-new-1", email="oauth-new@t.dev", name="New User")
    _, state = await start_authorize(client)

    location, frag = await do_callback(client, "google", state)
    assert location.startswith(f"{ALLOWED_REDIRECT}#")
    assert frag["access_token"][0] and frag["refresh_token"][0]
    assert int(frag["expires_in"][0]) > 0

    user = await db_session.scalar(select(User).where(User.email == "oauth-new@t.dev"))
    assert user is not None and user.role == "learner" and user.name == "New User"
    identity = await db_session.scalar(
        select(AuthIdentity).where(
            AuthIdentity.provider == "google", AuthIdentity.provider_subject == "g-new-1"
        )
    )
    assert identity is not None and identity.user_id == user.id
    audit_count = await db_session.scalar(
        select(func.count())
        .select_from(AuditLog)
        .where(AuditLog.action == "oauth_login", AuditLog.actor_id == user.id)
    )
    assert audit_count == 1


# ---- 4. 기존 이메일 자동 연결 ----

async def test_callback_links_existing_email_user(client, db_session, google_enabled, monkeypatch):
    existing = await make_user(db_session, "linkme@t.dev")
    mock_google(monkeypatch, sub="g-link-1", email="linkme@t.dev", name="Linker")

    _, state = await start_authorize(client)
    _, frag = await do_callback(client, "google", state)
    assert "access_token" in frag

    assert await count_users(db_session, "linkme@t.dev") == 1  # 신규 유저 생성 없음
    identity = await db_session.scalar(
        select(AuthIdentity).where(
            AuthIdentity.user_id == existing.id, AuthIdentity.provider == "google"
        )
    )
    assert identity is not None and identity.provider_subject == "g-link-1"


# ---- 5. 재로그인(같은 subject) ----

async def test_callback_relogin_same_subject(client, db_session, google_enabled, monkeypatch):
    mock_google(monkeypatch, sub="g-re-1", email="relogin@t.dev")

    _, state1 = await start_authorize(client)
    _, frag1 = await do_callback(client, "google", state1)
    _, state2 = await start_authorize(client)
    _, frag2 = await do_callback(client, "google", state2)

    assert frag2["refresh_token"][0] != frag1["refresh_token"][0]  # 새 세션 발급
    assert await count_users(db_session, "relogin@t.dev") == 1
    identity_count = await db_session.scalar(
        select(func.count())
        .select_from(AuthIdentity)
        .where(AuthIdentity.provider == "google", AuthIdentity.provider_subject == "g-re-1")
    )
    assert identity_count == 1


# ---- 6. state 재사용/불일치 ----

async def test_state_reuse_rejected(client, google_enabled, monkeypatch):
    mock_google(monkeypatch, sub="g-state-1", email="state@t.dev")
    _, state = await start_authorize(client)

    _, frag_first = await do_callback(client, "google", state)  # 일회 소진
    assert "access_token" in frag_first

    _, frag_reuse = await do_callback(client, "google", state)
    assert frag_reuse["error"] == ["INVALID_STATE"]


async def test_state_unknown_rejected(client, google_enabled):
    _, frag = await do_callback(client, "google", "state-that-never-existed")
    assert frag["error"] == ["INVALID_STATE"]


async def test_state_provider_mismatch_rejected(client, google_enabled, kakao_enabled, monkeypatch):
    mock_google(monkeypatch, sub="g-mismatch-1", email="mismatch@t.dev")
    _, state = await start_authorize(client, provider="google")

    _, frag = await do_callback(client, "kakao", state)  # google state로 kakao 콜백
    assert frag["error"] == ["INVALID_STATE"]


# ---- 7. kakao email 미제공 → 대체 이메일 ----

async def test_kakao_without_email_uses_placeholder(client, db_session, kakao_enabled, monkeypatch):
    mock_provider(
        monkeypatch,
        {
            "https://kapi.kakao.com/v2/user/me": {
                "id": 77001,
                "kakao_account": {"profile": {"nickname": "카카오러너"}},
            }
        },
    )
    _, state = await start_authorize(client, provider="kakao")
    _, frag = await do_callback(client, "kakao", state)
    assert "access_token" in frag

    placeholder = "kakao_77001@users.noreply.ssenbai.dev"
    user = await db_session.scalar(select(User).where(User.email == placeholder))
    assert user is not None and user.role == "learner" and user.name == "카카오러너"


# ---- 8. OAuth refresh 회전(세션 단위 개편 검증) ----

async def test_oauth_refresh_token_rotates(client, google_enabled, monkeypatch):
    mock_google(monkeypatch, sub="g-refresh-1", email="oauth-refresh@t.dev")
    _, state = await start_authorize(client)
    _, frag = await do_callback(client, "google", state)

    res = await client.post("/auth/refresh", json={"refresh_token": frag["refresh_token"][0]})
    assert res.status_code == 200, res.text
    rotated = res.json()
    assert rotated["refresh_token"] != frag["refresh_token"][0]
    assert rotated["user"]["email"] == "oauth-refresh@t.dev"

    # 구 refresh 재사용 → REFRESH_REUSED
    res_reuse = await client.post(
        "/auth/refresh", json={"refresh_token": frag["refresh_token"][0]}
    )
    assert res_reuse.status_code == 401
    assert res_reuse.json()["error"]["code"] == "REFRESH_REUSED"


# ---- 보너스: github primary 이메일 폴백 ----

async def test_github_primary_email_fallback(client, db_session, github_enabled, monkeypatch):
    mock_provider(
        monkeypatch,
        {
            "https://api.github.com/user": {"id": 88001, "login": "octo-learner", "email": None},
            "https://api.github.com/user/emails": [
                {"email": "secondary@t.dev", "primary": False},
                {"email": "octo-primary@t.dev", "primary": True},
            ],
        },
    )
    _, state = await start_authorize(client, provider="github")
    _, frag = await do_callback(client, "github", state)
    assert "access_token" in frag

    user = await db_session.scalar(select(User).where(User.email == "octo-primary@t.dev"))
    assert user is not None and user.name == "octo-learner"
    identity = await db_session.scalar(
        select(AuthIdentity).where(
            AuthIdentity.provider == "github", AuthIdentity.provider_subject == "88001"
        )
    )
    assert identity is not None and identity.user_id == user.id
