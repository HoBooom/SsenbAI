from fastapi import APIRouter

from app.core.deps import CurrentUser, DbSession
from app.domains.auth.schemas import UserOut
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
