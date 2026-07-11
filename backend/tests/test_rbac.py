"""F-AUTH-001 검증: 권한 매트릭스 전수 + 라우트 가드 403 (테스트 DB 필요)."""

import pytest

from app.domains.auth.permissions import PERMISSIONS, ROLES, is_allowed
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401

EXPECTED = {
    ("curriculum", "read"): {"learner", "instructor", "org_admin", "super_admin"},
    ("lesson", "read"): {"learner", "instructor", "org_admin", "super_admin"},
    ("lesson", "read_unpublished"): {"instructor", "org_admin", "super_admin"},
    ("content", "edit"): {"instructor", "org_admin", "super_admin"},
    ("validate", "execute"): {"learner", "instructor", "org_admin", "super_admin"},
    ("progress", "write_own"): {"learner", "instructor", "org_admin", "super_admin"},
    ("progress", "read_own"): {"learner", "instructor", "org_admin", "super_admin"},
    ("classes", "manage"): {"instructor", "org_admin", "super_admin"},
    ("org", "manage"): {"org_admin", "super_admin"},
    ("admin", "console"): {"super_admin"},
}


@pytest.mark.parametrize("resource,action", sorted(EXPECTED))
@pytest.mark.parametrize("role", ROLES)
def test_permission_matrix_exhaustive(resource, action, role):
    assert is_allowed(role, resource, action) == (role in EXPECTED[(resource, action)])


def test_matrix_has_no_untested_entries():
    declared = {(r, a) for r, actions in PERMISSIONS.items() for a in actions}
    assert declared == set(EXPECTED)


def test_unknown_resource_denied():
    assert not is_allowed("super_admin", "nope", "read")


@pytest.mark.integration
async def test_admin_route_forbidden_for_learner(client, db_session):
    await make_user(db_session, "rbac-learner@t.dev", role="learner")
    tokens = await login_tokens(client, "rbac-learner@t.dev")
    res = await client.get("/admin/ping", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"


@pytest.mark.integration
async def test_admin_route_allowed_for_super_admin(client, db_session):
    await make_user(db_session, "rbac-admin@t.dev", role="super_admin")
    tokens = await login_tokens(client, "rbac-admin@t.dev")
    res = await client.get("/admin/ping", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert res.status_code == 200
    assert res.json() == {"ok": True, "role": "super_admin"}
