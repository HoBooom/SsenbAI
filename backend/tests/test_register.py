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
            "is_worker": True,
            "is_university_student": False,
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
        json={"email": "noname@t.dev", "password": "pw-new-1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        },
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
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 201
    assert res.json()["user"]["marketing_opt_in"] is True


async def test_register_duplicate_email_409(client, db_session):
    await make_user(db_session, "dup@t.dev")
    res = await client.post(
        "/auth/register",
        json={"email": "dup@t.dev", "password": "pw-new-1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "EMAIL_EXISTS"


async def test_register_short_password_422(client):
    res = await client.post(
        "/auth/register", json={"email": "short@t.dev", "password": "1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        }
    )
    assert res.status_code == 422


async def test_register_without_phone_succeeds(client):
    """휴대폰 인증 미도입(2026-08-05) — phone은 선택 필드다."""
    res = await client.post(
        "/auth/register",
        json={
            "email": "nophone@t.dev",
            "password": "pw-new-1234",
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 201, res.text
    assert res.json()["user"]["phone"] is None


# ---- 가입 온보딩 프로필(F-AUTH-003) ----

async def test_register_saves_profile_and_completes_onboarding(client):
    res = await client.post(
        "/auth/register",
        json={
            "email": "student@t.dev",
            "password": "pw-new-1234",
            "is_worker": False,
            "is_university_student": True,
            "university": "서울대학교",
            "major": "컴퓨터공학부",
            "academic_year": 3,
        },
    )
    assert res.status_code == 201, res.text
    u = res.json()["user"]
    assert (u["university"], u["major"], u["academic_year"]) == ("서울대학교", "컴퓨터공학부", 3)
    assert u["onboarding_completed"] is True and u["onboarding_completed_at"]


async def test_register_worker_and_student_both_true(client):
    """독립 선택 — 재직 중 대학원생처럼 둘 다 참인 사람이 실제로 있다."""
    res = await client.post(
        "/auth/register",
        json={
            "email": "both@t.dev",
            "password": "pw-new-1234",
            "is_worker": True,
            "is_university_student": True,
            "university": "카이스트",
            "major": "전산학부",
            "academic_year": 1,
        },
    )
    assert res.status_code == 201, res.text
    u = res.json()["user"]
    assert u["is_worker"] is True and u["is_university_student"] is True


async def test_register_student_without_university_422(client):
    res = await client.post(
        "/auth/register",
        json={
            "email": "nouniv@t.dev",
            "password": "pw-new-1234",
            "is_worker": False,
            "is_university_student": True,
        },
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "PROFILE_INVALID"


async def test_register_non_student_with_university_422(client):
    """학생이 아닌데 학교 정보가 오면 거부 — 반쪽 데이터가 쌓이면 통계를 못 낸다."""
    res = await client.post(
        "/auth/register",
        json={
            "email": "ghost@t.dev",
            "password": "pw-new-1234",
            "is_worker": True,
            "is_university_student": False,
            "university": "서울대학교",
        },
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "PROFILE_INVALID"


@pytest.mark.parametrize("phone", ["12345678", "010 1234 5678", "010-1234-56789012345678", "abc-1234-5678"])
async def test_register_bad_phone_format_422(client, phone):
    res = await client.post(
        "/auth/register",
        json={"email": "badphone@t.dev", "password": "pw-new-1234", "phone": phone,
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 422


async def test_registered_user_can_login(client):
    await client.post(
        "/auth/register",
        json={"email": "roundtrip@t.dev", "password": "pw-new-1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        },
    )
    res = await client.post(
        "/auth/login", json={"email": "roundtrip@t.dev", "password": "pw-new-1234",
            "is_worker": True,
            "is_university_student": False,
        }
    )
    assert res.status_code == 200
