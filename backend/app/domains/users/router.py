from fastapi import APIRouter

from app.core.deps import CurrentUser, DbSession
from app.domains.auth import service as auth_service
from app.domains.auth.schemas import OnboardingProfile, UserOut
from app.domains.auth.service import user_out
from app.domains.users import service
from app.domains.users.schemas import (
    AccountDeleteRequest,
    ActivitySummary,
    IdentitiesOut,
    PasswordUpdate,
    ProfileUpdate,
)

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> UserOut:
    return user_out(user)


@router.put("/me/onboarding", response_model=UserOut)
async def complete_onboarding(
    body: OnboardingProfile, user: CurrentUser, db: DbSession
) -> UserOut:
    """소셜 로그인 계정이 학교·직장 정보를 채우는 자리(F-AUTH-003)."""
    fields = auth_service.validate_onboarding_profile(body)
    return user_out(await service.complete_onboarding(db, user, fields))


@router.patch("/me", response_model=UserOut)
async def update_me(body: ProfileUpdate, user: CurrentUser, db: DbSession) -> UserOut:
    updated = await service.update_profile(db, user, body)
    return user_out(updated)


@router.delete("/me", status_code=204)
async def delete_me(body: AccountDeleteRequest, user: CurrentUser, db: DbSession) -> None:
    await service.delete_account(db, user, body)


@router.put("/me/password", status_code=204)
async def update_password(body: PasswordUpdate, user: CurrentUser, db: DbSession) -> None:
    await service.change_password(db, user, body.current_password, body.new_password)


@router.get("/me/identities", response_model=IdentitiesOut)
async def my_identities(user: CurrentUser, db: DbSession) -> IdentitiesOut:
    return IdentitiesOut(items=await service.list_identities(db, user))


@router.get("/me/activity", response_model=ActivitySummary)
async def my_activity(user: CurrentUser, db: DbSession) -> ActivitySummary:
    return await service.activity_summary(db, user)
