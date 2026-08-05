"""F-ACCOUNT-002: PATCH /me 부분 업데이트·DELETE /me·활동 daily (테스트 DB 필요)."""

import pytest
from sqlalchemy import select

from app.core import security
from app.domains.auth.models import AuthIdentity, AuthSession
from app.domains.ops.models import AuditLog
from app.domains.users.models import User
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401

pytestmark = pytest.mark.integration

PHONE = "010-1234-5678"


def bearer(tokens: dict) -> dict:
    return {"Authorization": f"Bearer {tokens['access_token']}"}


# ---- PATCH /me 부분 업데이트 ----

async def test_patch_school_only_leaves_other_fields(client, db_session):
    await make_user(db_session, "p2-school@t.dev")
    tokens = await login_tokens(client, "p2-school@t.dev")

    res = await client.patch("/me", headers=bearer(tokens), json={"school": "쎈브대학교"})
    assert res.status_code == 200
    body = res.json()
    assert body["school"] == "쎈브대학교"
    assert body["name"] == "p2-school"  # 불변
    assert body["phone"] is None
    assert body["email_notifications"] is True
    assert body["marketing_opt_in"] is False


async def test_patch_empty_body_422(client, db_session):
    await make_user(db_session, "p2-empty@t.dev")
    tokens = await login_tokens(client, "p2-empty@t.dev")
    res = await client.patch("/me", headers=bearer(tokens), json={})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_patch_bad_phone_format_422(client, db_session):
    await make_user(db_session, "p2-badphone@t.dev")
    tokens = await login_tokens(client, "p2-badphone@t.dev")
    res = await client.patch("/me", headers=bearer(tokens), json={"phone": "010 1234"})
    assert res.status_code == 422


async def test_patch_empty_string_clears_school_and_phone(client, db_session):
    await make_user(db_session, "p2-clear@t.dev")
    tokens = await login_tokens(client, "p2-clear@t.dev")

    res = await client.patch(
        "/me", headers=bearer(tokens), json={"school": "쎈브대", "phone": PHONE}
    )
    assert res.json()["school"] == "쎈브대" and res.json()["phone"] == PHONE

    res = await client.patch("/me", headers=bearer(tokens), json={"school": "", "phone": ""})
    assert res.status_code == 200
    assert res.json()["school"] is None
    assert res.json()["phone"] is None


async def test_patch_toggles_roundtrip(client, db_session):
    await make_user(db_session, "p2-toggle@t.dev")
    tokens = await login_tokens(client, "p2-toggle@t.dev")

    res = await client.patch(
        "/me",
        headers=bearer(tokens),
        json={"email_notifications": False, "marketing_opt_in": True},
    )
    assert res.status_code == 200
    assert res.json()["email_notifications"] is False
    assert res.json()["marketing_opt_in"] is True

    res = await client.get("/me", headers=bearer(tokens))
    assert res.json()["email_notifications"] is False
    assert res.json()["marketing_opt_in"] is True


# ---- DELETE /me — password 계정 ----

async def test_delete_password_account_flow(client, db_session):
    user = await make_user(db_session, "p2-del@t.dev")
    user_id = user.id
    tokens = await login_tokens(client, "p2-del@t.dev")

    # 비밀번호 미제공 400
    res = await client.request("DELETE", "/me", headers=bearer(tokens), json={})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "CURRENT_PASSWORD_REQUIRED"

    # 비밀번호 불일치 401
    res = await client.request(
        "DELETE", "/me", headers=bearer(tokens), json={"password": "wrong-pw-999"}
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"

    # 정상 탈퇴 204
    res = await client.request(
        "DELETE", "/me", headers=bearer(tokens), json={"password": "pw-test-1234"}
    )
    assert res.status_code == 204

    # 구 access 토큰 거부(deleted_at 필터)
    res = await client.get("/me", headers=bearer(tokens))
    assert res.status_code == 401

    # DB 상태: soft delete + email 치환 + identities 삭제 + 세션 revoke + audit
    db_session.expire_all()
    row = await db_session.get(User, user_id)
    assert row.deleted_at is not None
    assert row.email.startswith("deleted:") and row.email.endswith(":p2-del@t.dev")
    identities = (
        await db_session.scalars(select(AuthIdentity).where(AuthIdentity.user_id == user_id))
    ).all()
    assert identities == []
    sessions = (
        await db_session.scalars(
            select(AuthSession).where(
                AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None)
            )
        )
    ).all()
    assert sessions == []
    audit = await db_session.scalar(
        select(AuditLog).where(AuditLog.actor_id == user_id, AuditLog.action == "account_deleted")
    )
    assert audit is not None

    # 같은 이메일 재가입 허용
    res = await client.post(
        "/auth/register",
        json={"email": "p2-del@t.dev", "password": "pw-again-1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 201, res.text


# ---- DELETE /me — 소셜 전용 계정 ----

async def _oauth_only_user(db, email: str) -> tuple[User, dict]:
    user = User(email=email, name="소셜러", role="learner")
    db.add(user)
    await db.flush()
    db.add(AuthIdentity(user_id=user.id, provider="google", provider_subject=f"sub-{email}"))
    await db.commit()
    access, _ = security.create_access_token(str(user.id), user.role)
    return user, {"Authorization": f"Bearer {access}"}


async def test_delete_social_only_account(client, db_session):
    user, headers = await _oauth_only_user(db_session, "p2-social@t.dev")

    # confirm_email 불일치 400
    res = await client.request(
        "DELETE", "/me", headers=headers, json={"confirm_email": "other@t.dev"}
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "CONFIRM_EMAIL_MISMATCH"

    # confirm_email 미제공도 400
    res = await client.request("DELETE", "/me", headers=headers, json={})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "CONFIRM_EMAIL_MISMATCH"

    # 정상 탈퇴 204
    res = await client.request(
        "DELETE", "/me", headers=headers, json={"confirm_email": "p2-social@t.dev"}
    )
    assert res.status_code == 204

    res = await client.get("/me", headers=headers)
    assert res.status_code == 401
