from typing import Annotated

import jwt
from fastapi import Depends, Header
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.redis import get_redis
from app.core.security import decode_access_token
from app.domains.users.models import User
from app.shared.errors import ApiError

DbSession = Annotated[AsyncSession, Depends(get_session)]


def get_redis_dep() -> Redis:
    return get_redis()

RedisDep = Annotated[Redis, Depends(get_redis_dep)]


async def get_current_user(
    db: DbSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise ApiError(401, "UNAUTHORIZED", "Bearer 토큰이 필요합니다")
    token = authorization.split(" ", 1)[1].strip()
    try:
        claims = decode_access_token(token)
    except jwt.PyJWTError:
        raise ApiError(401, "UNAUTHORIZED", "유효하지 않은 토큰입니다") from None

    user = await db.scalar(select(User).where(User.id == claims["sub"], User.deleted_at.is_(None)))
    if user is None or user.status != "active":
        raise ApiError(401, "UNAUTHORIZED", "사용자를 찾을 수 없습니다")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_optional_user(
    db: DbSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User | None:
    """비인증 허용 라우트용 — 토큰이 있으면 검증, 없으면 None."""
    if not authorization:
        return None
    return await get_current_user(db, authorization)


OptionalUser = Annotated[User | None, Depends(get_optional_user)]
