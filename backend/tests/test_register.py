"""POST /auth/register — 가입 즉시 자동 로그인, 중복 409, 검증 422 (테스트 DB 필요)."""

import pytest

from tests.app_fixtures import client, db_session, make_user, test_db  # noqa: F401

pytestmark = pytest.mark.integration

PHONE = "010-1234-5678"


async def test_register_creates_learner_and_logs_in(client):
    res = await client.post(
        "/auth/register",
        json={
            "email": "new@t.dev",
            "password": "pw-new-1234",
            "name": "새 학습자",
            "phone": PHONE,
        },
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["access_token"] and body["refresh_token"]
    assert body["user"]["role"] == "learner"
    assert body["user"]["name"] == "새 학습자"
    assert body["user"]["phone"] == PHONE
    assert body["user"]["marketing_opt_in"] is False
    assert body["user"]["email_notifications"] is True

    me = await client.get("/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200


async def test_register_name_defaults_to_email_localpart(client):
    res = await client.post(
        "/auth/register",
        json={"email": "noname@t.dev", "password": "pw-new-1234", "phone": PHONE},
    )
    assert res.status_code == 201
    assert res.json()["user"]["name"] == "noname"


async def test_register_marketing_opt_in_saved(client):
    res = await client.post(
        "/auth/register",
        json={
            "email": "mkt@t.dev",
            "password": "pw-new-1234",
            "phone": PHONE,
            "marketing_opt_in": True,
        },
    )
    assert res.status_code == 201
    assert res.json()["user"]["marketing_opt_in"] is True


async def test_register_duplicate_email_409(client, db_session):
    await make_user(db_session, "dup@t.dev")
    res = await client.post(
        "/auth/register",
        json={"email": "dup@t.dev", "password": "pw-new-1234", "phone": PHONE},
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "EMAIL_EXISTS"


async def test_register_short_password_422(client):
    res = await client.post(
        "/auth/register", json={"email": "short@t.dev", "password": "1234", "phone": PHONE}
    )
    assert res.status_code == 422


async def test_register_missing_phone_422(client):
    res = await client.post(
        "/auth/register", json={"email": "nophone@t.dev", "password": "pw-new-1234"}
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("phone", ["12345678", "010 1234 5678", "010-1234-56789012345678", "abc-1234-5678"])
async def test_register_bad_phone_format_422(client, phone):
    res = await client.post(
        "/auth/register",
        json={"email": "badphone@t.dev", "password": "pw-new-1234", "phone": phone},
    )
    assert res.status_code == 422


async def test_registered_user_can_login(client):
    await client.post(
        "/auth/register",
        json={"email": "roundtrip@t.dev", "password": "pw-new-1234", "phone": PHONE},
    )
    res = await client.post(
        "/auth/login", json={"email": "roundtrip@t.dev", "password": "pw-new-1234"}
    )
    assert res.status_code == 200
