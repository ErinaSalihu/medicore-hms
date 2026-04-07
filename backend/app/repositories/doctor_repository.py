from uuid import UUID

from sqlalchemy import select

from app.models.doctor import Department, Doctor, DoctorSchedule, Specialization
from app.models.room import Room
from app.repositories.base import BaseRepository


class DepartmentRepository(BaseRepository[Department]):
    def __init__(self, session) -> None:
        super().__init__(session, Department)


class SpecializationRepository(BaseRepository[Specialization]):
    def __init__(self, session) -> None:
        super().__init__(session, Specialization)


class DoctorRepository(BaseRepository[Doctor]):
    def __init__(self, session) -> None:
        super().__init__(session, Doctor)

    async def get_by_license_number(self, license_number: str) -> Doctor | None:
        stmt = select(Doctor).where(Doctor.license_number == license_number)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_department(self, department_id: UUID) -> list[Doctor]:
        stmt = select(Doctor).where(Doctor.department_id == department_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class DoctorScheduleRepository(BaseRepository[DoctorSchedule]):
    def __init__(self, session) -> None:
        super().__init__(session, DoctorSchedule)

    async def list_by_doctor(self, doctor_id: UUID) -> list[DoctorSchedule]:
        stmt = select(DoctorSchedule).where(DoctorSchedule.doctor_id == doctor_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class RoomRepository(BaseRepository[Room]):
    def __init__(self, session) -> None:
        super().__init__(session, Room)
