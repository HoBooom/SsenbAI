"""F-CORE-002 검증: 로그인 발급/refresh 회전/만료·위조 401/보호 라우트 (테스트 DB 필요)."""

import pytest

from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401

pytestmark = pytest.mark.integration


async def test_login_issues_pair(client, db_session):
    await make_user(db_session, "a@t.dev")
    body = await login_tokens(client, "a@t.dev")
    assert body["access_token"] and body["refresh_token"]
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "a@t.dev"
    assert body["user"]["role"] == "learner"


async def test_login_wrong_password_401(client, db_session):
    await make_user(db_session, "b@t.dev")
    res = await client.post("/auth/login", json={"email": "b@t.dev", "password": "nope-nope"})
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"


async def test_refresh_rotation(client, db_session):
    await make_user(db_session, "c@t.dev")
    first = await login_tokens(client, "c@t.dev")

    res = await client.post("/auth/refresh", json={"refresh_token": first["refresh_token"]})
    assert res.status_code == 200
    second = res.json()
    assert second["refresh_token"] != first["refresh_token"]

    # 구(회전된) refresh 재사용 → 401 REFRESH_REUSED + 세션 전체 무효화
    res = await client.post("/auth/refresh", json={"refresh_token": first["refresh_token"]})
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "REFRESH_REUSED"

    # 무효화됐으므로 최신 refresh도 거부
    res = await client.post("/auth/refresh", json={"refresh_token": second["refresh_token"]})
    assert res.status_code == 401


async def test_multi_device_refresh_rotates_independently(client, db_session):
    """refresh 해시가 세션 행에 저장(0002)되어 기기별 세션이 독립적으로 회전한다."""
    await make_user(db_session, "multi@t.dev")
    device_a = await login_tokens(client, "multi@t.dev")
    device_b = await login_tokens(client, "multi@t.dev")

    res_a = await client.post("/auth/refresh", json={"refresh_token": device_a["refresh_token"]})
    assert res_a.status_code == 200, res_a.text

    # A의 회전이 B 세션을 깨뜨리지 않는다
    res_b = await client.post("/auth/refresh", json={"refresh_token": device_b["refresh_token"]})
    assert res_b.status_code == 200, res_b.text

    # 회전된 새 토큰들도 각각 계속 유효
    res_a2 = await client.post(
        "/auth/refresh", json={"refresh_token": res_a.json()["refresh_token"]}
    )
    assert res_a2.status_code == 200, res_a2.text


async def test_protected_route_requires_token(client):
    res = await client.get("/me")
    assert res.status_code == 401

    res = await client.get("/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert res.status_code == 401


async def test_protected_route_with_valid_token(client, db_session):
    await make_user(db_session, "d@t.dev")
    body = await login_tokens(client, "d@t.dev")
    res = await client.get("/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert res.status_code == 200
    assert res.json()["email"] == "d@t.dev"


async def test_login_rate_limited(client, db_session):
    await make_user(db_session, "e@t.dev")
    last = None
    for _ in range(12):
        last = await client.post("/auth/login", json={"email": "e@t.dev", "password": "nope-nope"})
    assert last.status_code == 429
    assert last.json()["error"]["code"] == "RATE_LIMITED"
