import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.security import get_password_hash
from app.database import Base
from app.dependencies import get_db
from app.main import app
from app.models.user import Role, User


@pytest_asyncio.fixture
async def staff_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = _get_db

    staff_role = Role(id=uuid.uuid4(), name="staff", description="Staff")
    uid = uuid.uuid4()
    user = User(
        id=uid,
        email="staff@example.com",
        password_hash=get_password_hash("password12345"),
        full_name="Staff User",
        is_active=True,
    )
    user.roles.append(staff_role)
    async with session_factory() as s:
        s.add(staff_role)
        s.add(user)
        await s.commit()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        login = await ac.post(
            "/api/v1/auth/login",
            json={"email": "staff@example.com", "password": "password12345"},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_list_patients_empty(staff_client: AsyncClient):
    res = await staff_client.get("/api/v1/patients")
    assert res.status_code == 200
    assert res.json() == []
