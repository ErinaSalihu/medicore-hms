import uuid
from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.security import get_password_hash
from app.database import Base
from app.dependencies import get_db
from app.main import app
from app.models.appointment import Appointment
from app.models.doctor import Department, Doctor, Specialization
from app.models.patient import Patient
from app.models.user import Role, User


@pytest_asyncio.fixture
async def doctor_client():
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

    role = Role(id=uuid.uuid4(), name="doctor", description="Doctor")
    uid = uuid.uuid4()
    user = User(
        id=uid,
        email="dr@example.com",
        password_hash=get_password_hash("password12345"),
        full_name="Dr Who",
        is_active=True,
    )
    user.roles.append(role)
    dept = Department(id=uuid.uuid4(), name="Cardiology", code="CARD")
    spec = Specialization(id=uuid.uuid4(), name="General")
    doctor = Doctor(
        id=uuid.uuid4(),
        user_id=uid,
        department_id=dept.id,
        specialization_id=spec.id,
        license_number="LIC-1",
        display_name="Dr Who",
        created_by=uid,
        updated_by=uid,
    )
    patient = Patient(
        id=uuid.uuid4(),
        medical_record_number="MRN-1",
        first_name="Pat",
        last_name="Ient",
        date_of_birth=datetime(1990, 1, 1).date(),
        created_by=uid,
        updated_by=uid,
    )
    start = datetime.now(timezone.utc) + timedelta(days=1)
    appt = Appointment(
        id=uuid.uuid4(),
        patient_id=patient.id,
        doctor_id=doctor.id,
        scheduled_at=start,
        duration_minutes=30,
        status="scheduled",
        created_by=uid,
        updated_by=uid,
    )
    async with session_factory() as s:
        s.add_all([role, user, dept, spec, doctor, patient, appt])
        await s.commit()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        login = await ac.post(
            "/api/v1/auth/login",
            json={"email": "dr@example.com", "password": "password12345"},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_list_appointments(doctor_client: AsyncClient):
    res = await doctor_client.get("/api/v1/appointments")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["status"] == "scheduled"
