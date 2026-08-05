"""마이페이지·계정 관리 (F-ACCOUNT-001·F-ACCOUNT-002, api-spec §1 '계정 관리')."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import Date, cast, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.domains.auth.models import AuthIdentity, AuthSession
from app.domains.ops.models import AuditLog
from app.domains.progress.models import Progress, UserCellState, UserSectionState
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


async def complete_onboarding(db: AsyncSession, user: User, fields: dict) -> User:
    """소셜 로그인 계정의 프로필 채우기 — 이미 완료된 계정도 멱등하게 갱신한다.

    이메일 가입은 가입 요청에 프로필이 함께 오지만, OAuth는 provider가 주는
    정보에 학교·직장 여부가 없다. 그래서 최초 로그인 뒤 별도로 받는다.
    """
    for key, value in fields.items():
        setattr(user, key, value)
    if user.onboarding_completed_at is None:
        user.onboarding_completed_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(user)
    return user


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
    # 최근 학습일·히트맵은 **셀 실행과 절 열람을 함께** 센다.
    # 셀 기록만 보면 개념 전용 레슨(현재 수학 11개 전부)은 매일 공부해도 "아직 없음"과
    # 빈 히트맵으로 남는다 — 학습자에게는 기록이 통째로 없는 것처럼 보인다.
    last_cell = await db.scalar(
        select(func.max(UserCellState.last_run_at)).where(UserCellState.user_id == user.id)
    )
    last_section = await db.scalar(
        select(func.max(UserSectionState.updated_at)).where(
            UserSectionState.user_id == user.id
        )
    )
    last_run = max((t for t in (last_cell, last_section) if t is not None), default=None)

    # 최근 365일 일일 활동 수 — UTC date_trunc('day') 그룹 (api-spec §1).
    # 정답 셀 1건과 학습한 절 1건을 각각 활동 1로 세어 합산한다(히트맵은 농도 표시라
    # 같은 절에서 둘 다 발생하면 그만큼 진하게 나오는 것이 의도에 맞다).
    since = datetime.now(UTC) - timedelta(days=365)
    cell_day = cast(
        func.date_trunc("day", func.timezone("UTC", UserCellState.correct_at)), Date
    )
    cell_days = (
        select(cell_day.label("day"))
        .where(
            UserCellState.user_id == user.id,
            UserCellState.correct_at.is_not(None),
            UserCellState.correct_at >= since,
        )
    )
    section_day = cast(
        func.date_trunc("day", func.timezone("UTC", UserSectionState.updated_at)), Date
    )
    section_days = (
        select(section_day.label("day"))
        .where(
            UserSectionState.user_id == user.id,
            UserSectionState.updated_at >= since,
        )
    )
    activity = cell_days.union_all(section_days).subquery()
    rows = (
        await db.execute(
            select(activity.c.day, func.count())
            .group_by(activity.c.day)
            .order_by(activity.c.day)
        )
    ).all()

    return ActivitySummary(
        completed_lessons=int(completed or 0),
        in_progress_lessons=int(in_progress or 0),
        last_learned_at=last_run.isoformat() if last_run else None,
        daily=[DailyActivity(date=d.isoformat(), count=int(c)) for d, c in rows],
    )
