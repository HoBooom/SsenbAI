"""RBAC 권한 매트릭스 (명세 §11 / api-spec.md §5 — 이 파일이 정본)."""

from fastapi import Depends

from app.core.deps import CurrentUser
from app.domains.users.models import User
from app.shared.errors import ApiError

ROLES = ("learner", "instructor", "org_admin", "super_admin")

_ALL = set(ROLES)
_INSTRUCTOR_UP = {"instructor", "org_admin", "super_admin"}
_ORG_ADMIN_UP = {"org_admin", "super_admin"}
_SUPER = {"super_admin"}

PERMISSIONS: dict[str, dict[str, set[str]]] = {
    "curriculum": {"read": _ALL},
    "lesson": {"read": _ALL, "read_unpublished": _INSTRUCTOR_UP},
    "content": {"edit": _INSTRUCTOR_UP},  # F-CONTENT-001 §7 인라인 편집
    "validate": {"execute": _ALL},
    "progress": {"write_own": _ALL, "read_own": _ALL},
    "classes": {"manage": _INSTRUCTOR_UP},
    "org": {"manage": _ORG_ADMIN_UP},
    "admin": {"console": _SUPER},
}


def is_allowed(role: str, resource: str, action: str) -> bool:
    return role in PERMISSIONS.get(resource, {}).get(action, set())


def require_permission(resource: str, action: str):
    """라우트 가드 의존성: 미허용 역할이면 403."""

    async def guard(user: CurrentUser) -> User:
        if not is_allowed(user.role, resource, action):
            raise ApiError(403, "FORBIDDEN", f"{resource}.{action} 권한이 없습니다")
        return user

    return Depends(guard)


def can_read_unpublished(user: User | None) -> bool:
    return user is not None and is_allowed(user.role, "lesson", "read_unpublished")
