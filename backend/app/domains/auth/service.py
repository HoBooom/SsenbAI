from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.domains.auth.models import AuthIdentity, AuthSession
from app.domains.auth.oauth import OAuthError, OAuthUserInfo
from app.domains.auth.schemas import OnboardingProfile, TokenPair, UserOut
from app.domains.ops.models import AuditLog
from app.domains.users.models import User
from app.shared.errors import ApiError


def user_out(user: User) -> UserOut:
    return UserOut(
        id=str(user.id),
        email=user.email,
        name=user.name,
        role=user.role,
        created_at=user.created_at.isoformat() if user.created_at else "",
        school=user.school,
        phone=user.phone,
        email_notifications=user.email_notifications,
        marketing_opt_in=user.marketing_opt_in,
        is_worker=user.is_worker,
        is_university_student=user.is_university_student,
        university=user.university,
        major=user.major,
        academic_year=user.academic_year,
        onboarding_completed=user.onboarding_completed_at is not None,
        onboarding_completed_at=(
            user.onboarding_completed_at.isoformat() if user.onboarding_completed_at else None
        ),
    )


def _token_pair(user: User, access: str, expires_in: int, refresh_plain: str) -> TokenPair:
    return TokenPair(
        access_token=access,
        refresh_token=refresh_plain,
        expires_in=expires_in,
        user=user_out(user),
    )


async def _issue_pair(db: AsyncSession, user: User) -> TokenPair:
    """refresh 해시를 세션 행에 저장(0002) — 세션 단위 회전으로 다중 기기 지원."""
    access, expires_in = security.create_access_token(str(user.id), user.role)
    refresh_plain, refresh_hash, jti = security.new_refresh_token()

    db.add(
        AuthSession(
            user_id=user.id,
            refresh_jti=jti,
            refresh_token_hash=refresh_hash,
            expires_at=security.refresh_expiry(),
        )
    )
    await db.commit()
    return _token_pair(user, access, expires_in, refresh_plain)


def validate_onboarding_profile(profile: OnboardingProfile) -> dict:
    """학생 조건부 필드를 정규화하고 계약 위반을 PROFILE_INVALID로 통일한다.

    DB에도 같은 규칙의 CHECK 제약이 있다. 여기서 먼저 거르는 이유는 사용자에게
    무엇이 잘못됐는지 말해 주기 위해서다 — DB 제약은 마지막 그물이다.
    """
    university = profile.university.strip() if profile.university is not None else None
    major = profile.major.strip() if profile.major is not None else None

    if profile.is_university_student:
        valid = (
            bool(university)
            and len(university) <= 160
            and bool(major)
            and len(major) <= 160
            and profile.academic_year in range(1, 7)
        )
        if not valid:
            raise ApiError(
                422, "PROFILE_INVALID", "대학생은 대학, 학과, 학년(1~6)을 모두 입력해야 합니다"
            )
    elif university is not None or major is not None or profile.academic_year is not None:
        raise ApiError(
            422, "PROFILE_INVALID", "대학생이 아니면 대학, 학과, 학년을 입력할 수 없습니다"
        )

    return {
        "is_worker": profile.is_worker,
        "is_university_student": profile.is_university_student,
        "university": university,
        "major": major,
        "academic_year": profile.academic_year,
    }


async def register(
    db: AsyncSession,
    email: str,
    password: str,
    name: str,
    profile: OnboardingProfile,
    phone: str | None = None,
    marketing_opt_in: bool = False,
) -> TokenPair:
    """이메일 회원가입 — 즉시 자동 로그인(TokenPair 반환), role=learner."""
    existing = await db.scalar(select(User).where(User.email == email))
    if existing is not None:
        raise ApiError(409, "EMAIL_EXISTS", "이미 가입된 이메일입니다")

    fields = validate_onboarding_profile(profile)
    user = User(
        email=email,
        name=name.strip() or email.split("@")[0],
        role="learner",
        phone=phone,
        marketing_opt_in=marketing_opt_in,
        onboarding_completed_at=datetime.now(UTC),
        **fields,
    )
    db.add(user)
    await db.flush()
    db.add(
        AuthIdentity(
            user_id=user.id,
            provider="password",
            password_hash=security.hash_password(password),
        )
    )
    return await _issue_pair(db, user)


async def login(db: AsyncSession, email: str, password: str) -> TokenPair:
    user = await db.scalar(select(User).where(User.email == email, User.deleted_at.is_(None)))
    if user is None or user.status != "active":
        raise ApiError(401, "INVALID_CREDENTIALS", "이메일 또는 비밀번호가 올바르지 않습니다")

    identity = await db.scalar(
        select(AuthIdentity).where(AuthIdentity.user_id == user.id, AuthIdentity.provider == "password")
    )
    if (
        identity is None
        or not identity.password_hash
        or not security.verify_password(password, identity.password_hash)
    ):
        raise ApiError(401, "INVALID_CREDENTIALS", "이메일 또는 비밀번호가 올바르지 않습니다")

    return await _issue_pair(db, user)


async def _revoke_all_sessions(db: AsyncSession, user_id) -> None:
    await db.execute(
        update(AuthSession)
        .where(AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=datetime.now(UTC))
    )


async def refresh(db: AsyncSession, refresh_plain: str) -> TokenPair:
    parsed = security.split_refresh_token(refresh_plain)
    if parsed is None:
        raise ApiError(401, "UNAUTHORIZED", "유효하지 않은 refresh 토큰입니다")
    jti, _ = parsed

    session = await db.scalar(select(AuthSession).where(AuthSession.refresh_jti == jti))
    if session is None:
        raise ApiError(401, "UNAUTHORIZED", "유효하지 않은 refresh 토큰입니다")

    # 회전 감지: revoke된 세션의 refresh 재사용 → 계정 세션 전체 무효화(탈취 신호)
    if session.revoked_at is not None:
        await _revoke_all_sessions(db, session.user_id)
        await db.commit()
        raise ApiError(401, "REFRESH_REUSED", "재사용된 refresh 토큰입니다. 다시 로그인하세요")

    now = datetime.now(UTC)
    user = await db.scalar(
        select(User).where(User.id == session.user_id, User.deleted_at.is_(None))
    )
    if (
        user is None
        or user.status != "active"
        or session.refresh_token_hash is None
        or session.expires_at < now
        or not security.verify_refresh_token(refresh_plain, session.refresh_token_hash)
    ):
        raise ApiError(401, "UNAUTHORIZED", "유효하지 않은 refresh 토큰입니다")

    session.revoked_at = now  # 회전: 구 세션 revoke 후 새 세션 발급
    return await _issue_pair(db, user)


async def logout(db: AsyncSession, user: User) -> None:
    await _revoke_all_sessions(db, user.id)
    await db.commit()


async def oauth_login(db: AsyncSession, provider: str, info: OAuthUserInfo) -> TokenPair:
    """계정 확정(api-spec §1): ① identity 일치 ② email 일치 시 자동 연결 ③ 신규 learner 생성."""
    identity = await db.scalar(
        select(AuthIdentity).where(
            AuthIdentity.provider == provider,
            AuthIdentity.provider_subject == info.subject,
        )
    )
    if identity is not None:
        user = await db.scalar(
            select(User).where(User.id == identity.user_id, User.deleted_at.is_(None))
        )
        if user is None or user.status != "active":
            raise OAuthError("USER_SUSPENDED")
    else:
        # kakao 등 email 미제공 시 대체 이메일 (api-spec §1)
        email = info.email or f"{provider}_{info.subject}@users.noreply.ssenbai.dev"
        user = await db.scalar(select(User).where(User.email == email, User.deleted_at.is_(None)))
        if user is not None:
            if user.status != "active":
                raise OAuthError("USER_SUSPENDED")
            # uq(user_id, provider) — 같은 provider의 다른 subject가 이미 연결돼 있으면 충돌
            existing = await db.scalar(
                select(AuthIdentity).where(
                    AuthIdentity.user_id == user.id, AuthIdentity.provider == provider
                )
            )
            if existing is not None:
                raise OAuthError("IDENTITY_CONFLICT")
        else:
            user = User(email=email, name=info.name, role="learner")
            db.add(user)
            await db.flush()
        db.add(AuthIdentity(user_id=user.id, provider=provider, provider_subject=info.subject))

    db.add(
        AuditLog(
            actor_id=user.id,
            action="oauth_login",
            resource=provider,
            detail={"provider_subject": info.subject},
        )
    )
    return await _issue_pair(db, user)  # commit은 _issue_pair에서 일괄
