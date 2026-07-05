"""마이페이지·계정 관리 (F-ACCOUNT-001·F-ACCOUNT-002, api-spec §1 '계정 관리')."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import Date, cast, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.domains.auth.models import AuthIdentity, AuthSession
from app.domains.ops.models import AuditLog
from app.domains.progress.models import Progress, UserCellState
from app.domains.users.models import User
from app.domains.users.schemas import (
    AccountDeleteRequest,
    ActivitySummary,
    DailyActivity,
    IdentityItem,
    ProfileUpdate,
)
from app.shared.errors import ApiError

IDENTITY_PROVIDERS = ("password", "google", "github", "kakao", "naver")


async def update_profile(db: AsyncSession, user: User, patch: ProfileUpdate) -> User:
    """부분 업데이트 — 전달된 필드만 반영. school/phone은 빈 문자열로 삭제(null)."""
    data = patch.model_dump(exclude_unset=True)
    if data.get("name") is not None:
        user.name = data["name"].strip()
    if "school" in data and data["school"] is not None:
        user.school = data["school"].strip() or None
    if "phone" in data and data["phone"] is not None:
        user.phone = data["phone"] or None
    if data.get("email_notifications") is not None:
        user.email_notifications = data["email_notifications"]
    if data.get("marketing_opt_in") is not None:
        user.marketing_opt_in = data["marketing_opt_in"]
    await db.commit()
    return user


async def change_password(db: AsyncSession, user: User, current: str | None, new: str) -> None:
    """password identity 있으면 current 검증 후 교체, 없으면(소셜 전용) 신규 설정."""
    identity = await db.scalar(
        select(AuthIdentity).where(
            AuthIdentity.user_id == user.id, AuthIdentity.provider == "password"
        )
    )
    if identity is not None and identity.password_hash:
        if not current:
            raise ApiError(400, "CURRENT_PASSWORD_REQUIRED", "현재 비밀번호를 입력해주세요")
        if not security.verify_password(current, identity.password_hash):
            raise ApiError(401, "INVALID_CREDENTIALS", "현재 비밀번호가 올바르지 않습니다")
        identity.password_hash = security.hash_password(new)
    elif identity is not None:
        identity.password_hash = security.hash_password(new)
    else:
        db.add(
            AuthIdentity(
                user_id=user.id,
                provider="password",
                password_hash=security.hash_password(new),
            )
        )
    await db.commit()


async def delete_account(db: AsyncSession, user: User, body: AccountDeleteRequest) -> None:
    """탈퇴(soft delete) — api-spec §1: 검증 → audit → 세션 revoke → identity 삭제 → email 치환."""
    identity = await db.scalar(
        select(AuthIdentity).where(
            AuthIdentity.user_id == user.id, AuthIdentity.provider == "password"
        )
    )
    if identity is not None and identity.password_hash:
        if not body.password:
            raise ApiError(400, "CURRENT_PASSWORD_REQUIRED", "비밀번호를 입력해주세요")
        if not security.verify_password(body.password, identity.password_hash):
            raise ApiError(401, "INVALID_CREDENTIALS", "비밀번호가 올바르지 않습니다")
    else:  # 소셜 전용 — 본인 이메일 확인
        if not body.confirm_email or body.confirm_email != user.email:
            raise ApiError(400, "CONFIRM_EMAIL_MISMATCH", "이메일이 일치하지 않습니다")

    now = datetime.now(UTC)
    db.add(
        AuditLog(
            actor_id=user.id,
            action="account_deleted",
            resource=f"user:{user.id}",
            detail={"email": user.email},
        )
    )
    await db.execute(
        update(AuthSession)
        .where(AuthSession.user_id == user.id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    await db.execute(delete(AuthIdentity).where(AuthIdentity.user_id == user.id))
    user.deleted_at = now
    # email 치환 — 같은 이메일 재가입 허용 (varchar(255) 초과분은 잘라냄)
    user.email = f"deleted:{uuid4().hex[:8]}:{user.email}"[:255]
    await db.commit()


async def list_identities(db: AsyncSession, user: User) -> list[IdentityItem]:
    rows = (
        await db.scalars(select(AuthIdentity).where(AuthIdentity.user_id == user.id))
    ).all()
    by_provider = {r.provider: r for r in rows}
    items: list[IdentityItem] = []
    for provider in IDENTITY_PROVIDERS:
        row = by_provider.get(provider)
        # password identity는 hash가 실제로 설정된 경우만 '연결됨'(소셜 전용 계정 대비)
        connected = row is not None and (provider != "password" or bool(row.password_hash))
        items.append(
            IdentityItem(
                provider=provider,
                connected=connected,
                created_at=row.created_at.isoformat() if connected and row.created_at else None,
            )
        )
    return items


async def activity_summary(db: AsyncSession, user: User) -> ActivitySummary:
    completed, in_progress = (
        await db.execute(
            select(
                func.count().filter(Progress.status == "completed"),
                func.count().filter(Progress.status == "started"),
            ).where(Progress.user_id == user.id)
        )
    ).one()
    last_run = await db.scalar(
        select(func.max(UserCellState.last_run_at)).where(UserCellState.user_id == user.id)
    )

    # 최근 365일 일일 정답 셀 수 — correct_at 기준, UTC date_trunc('day') 그룹 (api-spec §1)
    day = cast(
        func.date_trunc("day", func.timezone("UTC", UserCellState.correct_at)), Date
    )
    since = datetime.now(UTC) - timedelta(days=365)
    rows = (
        await db.execute(
            select(day, func.count())
            .where(
                UserCellState.user_id == user.id,
                UserCellState.correct_at.is_not(None),
                UserCellState.correct_at >= since,
            )
            .group_by(day)
            .order_by(day)
        )
    ).all()

    return ActivitySummary(
        completed_lessons=int(completed or 0),
        in_progress_lessons=int(in_progress or 0),
        last_learned_at=last_run.isoformat() if last_run else None,
        daily=[DailyActivity(date=d.isoformat(), count=int(c)) for d, c in rows],
    )
