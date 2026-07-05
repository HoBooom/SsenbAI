"""운영/관리 라우트 — MVP는 RBAC 검증용 최소 엔드포인트만."""

from fastapi import APIRouter

from app.domains.auth.permissions import require_permission
from app.domains.users.models import User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/ping")
async def admin_ping(user: User = require_permission("admin", "console")):
    return {"ok": True, "role": user.role}
