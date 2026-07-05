"""FastAPI 앱 + 테스트 DB + fakeredis 픽스처 (docker db 필요 → integration 마커)."""

import pytest
from fakeredis import FakeAsyncRedis
from httpx import ASGITransport, AsyncClient

from app.core import security
from app.core.db import get_session
from app.core.deps import get_redis_dep
from app.domains.auth.models import AuthIdentity
from app.domains.users.models import User
from tests.db_utils import create_schema, make_test_engine


@pytest.fixture(scope="session")
async def test_db():
    try:
        engine, sessionmaker = make_test_engine()
        await create_schema(engine)
    except Exception as e:  # docker db 미기동
        pytest.skip(f"test database unavailable: {e}")
    yield sessionmaker
    await engine.dispose()


@pytest.fixture
async def db_session(test_db):
    async with test_db() as session:
        yield session


@pytest.fixture
async def client(test_db):
    from app.main import create_app

    app = create_app()
    fake = FakeAsyncRedis(decode_responses=True)

    async def override_session():
        async with test_db() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_redis_dep] = lambda: fake

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    await fake.aclose()


async def make_user(db, email: str, role: str = "learner", password: str = "pw-test-1234") -> User:
    user = User(email=email, name=email.split("@")[0], role=role)
    db.add(user)
    await db.flush()
    db.add(
        AuthIdentity(
            user_id=user.id,
            provider="password",
            password_hash=security.hash_password(password),
        )
    )
    await db.commit()
    return user


async def login_tokens(client, email: str, password: str = "pw-test-1234") -> dict:
    res = await client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()
