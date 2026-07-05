"""F-ACCOUNT-001: PATCH /me·PUT /me/password·GET /me/identities·/me/activity (테스트 DB 필요)."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from app.core import security
from app.domains.auth.models import AuthIdentity
from app.domains.progress.models import Progress, UserCellState
from app.domains.users.models import User
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration


def bearer(tokens: dict) -> dict:
    return {"Authorization": f"Bearer {tokens['access_token']}"}


async def test_me_includes_created_at(client, db_session):
    await make_user(db_session, "acct-created@t.dev")
    tokens = await login_tokens(client, "acct-created@t.dev")
    res = await client.get("/me", headers=bearer(tokens))
    assert res.status_code == 200
    assert res.json()["created_at"]  # ISO 문자열


async def test_patch_me_updates_name(client, db_session):
    await make_user(db_session, "acct-name@t.dev")
    tokens = await login_tokens(client, "acct-name@t.dev")

    res = await client.patch("/me", headers=bearer(tokens), json={"name": "새 이름"})
    assert res.status_code == 200
    assert res.json()["name"] == "새 이름"

    res = await client.get("/me", headers=bearer(tokens))
    assert res.json()["name"] == "새 이름"


async def test_patch_me_rejects_empty_name(client, db_session):
    await make_user(db_session, "acct-empty@t.dev")
    tokens = await login_tokens(client, "acct-empty@t.dev")
    res = await client.patch("/me", headers=bearer(tokens), json={"name": ""})
    assert res.status_code == 422


async def test_password_change_and_relogin(client, db_session):
    await make_user(db_session, "acct-pw@t.dev")
    tokens = await login_tokens(client, "acct-pw@t.dev")

    res = await client.put(
        "/me/password",
        headers=bearer(tokens),
        json={"current_password": "pw-test-1234", "new_password": "pw-changed-5678"},
    )
    assert res.status_code == 204

    res = await client.post(
        "/auth/login", json={"email": "acct-pw@t.dev", "password": "pw-test-1234"}
    )
    assert res.status_code == 401
    res = await client.post(
        "/auth/login", json={"email": "acct-pw@t.dev", "password": "pw-changed-5678"}
    )
    assert res.status_code == 200


async def test_password_change_wrong_current_401(client, db_session):
    await make_user(db_session, "acct-wrong@t.dev")
    tokens = await login_tokens(client, "acct-wrong@t.dev")
    res = await client.put(
        "/me/password",
        headers=bearer(tokens),
        json={"current_password": "nope-nope-1", "new_password": "pw-changed-5678"},
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"


async def test_password_change_missing_current_400(client, db_session):
    await make_user(db_session, "acct-nocur@t.dev")
    tokens = await login_tokens(client, "acct-nocur@t.dev")
    res = await client.put(
        "/me/password", headers=bearer(tokens), json={"new_password": "pw-changed-5678"}
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "CURRENT_PASSWORD_REQUIRED"


async def test_password_short_422(client, db_session):
    await make_user(db_session, "acct-short@t.dev")
    tokens = await login_tokens(client, "acct-short@t.dev")
    res = await client.put(
        "/me/password",
        headers=bearer(tokens),
        json={"current_password": "pw-test-1234", "new_password": "1234"},
    )
    assert res.status_code == 422


async def _oauth_only_user(db) -> tuple[User, dict]:
    """password identity 없는 소셜 전용 유저 + 직접 발급한 access 헤더."""
    user = User(email="acct-social@t.dev", name="소셜러", role="learner")
    db.add(user)
    await db.flush()
    db.add(AuthIdentity(user_id=user.id, provider="google", provider_subject="sub-acct-1"))
    await db.commit()
    access, _ = security.create_access_token(str(user.id), user.role)
    return user, {"Authorization": f"Bearer {access}"}


async def test_social_only_user_sets_password_without_current(client, db_session):
    user, headers = await _oauth_only_user(db_session)

    res = await client.put("/me/password", headers=headers, json={"new_password": "pw-first-1234"})
    assert res.status_code == 204

    res = await client.post(
        "/auth/login", json={"email": "acct-social@t.dev", "password": "pw-first-1234"}
    )
    assert res.status_code == 200

    # 설정 후에는 password identity가 '연결됨'으로 보인다
    res = await client.get("/me/identities", headers=headers)
    items = {it["provider"]: it for it in res.json()["items"]}
    assert items["password"]["connected"] is True
    assert items["google"]["connected"] is True


async def test_identities_shape_five_providers(client, db_session):
    await make_user(db_session, "acct-idn@t.dev")
    tokens = await login_tokens(client, "acct-idn@t.dev")
    res = await client.get("/me/identities", headers=bearer(tokens))
    assert res.status_code == 200
    items = res.json()["items"]
    assert [it["provider"] for it in items] == ["password", "google", "github", "kakao", "naver"]
    by = {it["provider"]: it for it in items}
    assert by["password"]["connected"] is True and by["password"]["created_at"]
    assert all(by[p]["connected"] is False for p in ("google", "github", "kakao", "naver"))


async def test_activity_summary(client, db_session, seeded):
    user = await make_user(db_session, "acct-act@t.dev")
    tokens = await login_tokens(client, "acct-act@t.dev")

    # 빈 상태
    res = await client.get("/me/activity", headers=bearer(tokens))
    assert res.json() == {
        "completed_lessons": 0,
        "in_progress_lessons": 0,
        "last_learned_at": None,
        "daily": [],
    }

    # 진도 시드: seeded 픽스처가 참조 레슨을 적재해 둠
    from app.domains.curriculum.models import Cell, Lesson, Notebook

    lesson = await db_session.scalar(
        select(Lesson).where(Lesson.lesson_id == "cv.image-classifier-cnn")
    )
    nb = await db_session.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    cells = (
        (await db_session.scalars(select(Cell).where(Cell.notebook_id == nb.id))).all()
    )
    code_cells = [c for c in cells if c.type == "code"][:2]
    now = datetime.now(UTC)
    for i, c in enumerate(code_cells):
        db_session.add(
            UserCellState(
                user_id=user.id,
                cell_id=c.id,
                framework="pytorch",
                difficulty="medium" if i == 0 else "easy",
                status="correct",
                attempts=i + 1,
                correct_at=now,
                last_run_at=now,
            )
        )
    db_session.add(Progress(user_id=user.id, lesson_id=lesson.id, status="completed"))
    await db_session.commit()

    res = await client.get("/me/activity", headers=bearer(tokens))
    body = res.json()
    assert body["completed_lessons"] == 1
    assert body["in_progress_lessons"] == 0
    assert body["last_learned_at"] is not None
    # daily: 오늘(UTC) 하루에 정답 셀 2개
    assert body["daily"] == [{"date": now.date().isoformat(), "count": 2}]
    assert "correct_cells" not in body and "max_difficulty" not in body
