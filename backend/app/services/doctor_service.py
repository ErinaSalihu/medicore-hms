from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.audit import AuditLog
from app.models.doctor import Department, Doctor, DoctorSchedule, Specialization
from app.repositories.audit_repository import AuditRepository
from app.repositories.doctor_repository import (
    DepartmentRepository,
    DoctorRepository,
    DoctorScheduleRepository,
    SpecializationRepository,
)
from app.schemas.doctor import DoctorCreate, DoctorScheduleCreate


class DoctorService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.doctors = DoctorRepository(session)
        self.departments = DepartmentRepository(session)
        self.specs = SpecializationRepository(session)
        self.schedules = DoctorScheduleRepository(session)
        self.audit = AuditRepository(session)

    async def _audit(
        self,
        *,
        actor_id: UUID | None,
        user_id: UUID | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict | None,
        ip: str | None,
    ) -> None:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip,
            created_by=actor_id,
            updated_by=actor_id,
        )
        await self.audit.create(log)

    async def list_departments(self) -> list[Department]:
        return await self.departments.get_all(limit=500)

    async def list_specializations(self) -> list[Specialization]:
        return await self.specs.get_all(limit=500)

    async def list_doctors(self, department_id: UUID | None) -> list[Doctor]:
        if department_id is None:
            return await self.doctors.get_all(limit=500)
        return await self.doctors.list_by_department(department_id)

    async def get_doctor(self, doctor_id: UUID) -> Doctor:
        d = await self.doctors.get(doctor_id)
        if d is None:
            raise NotFoundError("Doctor not found")
        return d

    async def create_doctor(self, data: DoctorCreate, actor_id: UUID, ip: str | None) -> Doctor:
        if await self.departments.get(data.department_id) is None:
            raise NotFoundError("Department not found")
        if await self.specs.get(data.specialization_id) is None:
            raise NotFoundError("Specialization not found")
        if await self.doctors.get_by_license_number(data.license_number) is not None:
            raise ConflictError("License number already registered")
        doctor = Doctor(
            user_id=data.user_id,
            department_id=data.department_id,
            specialization_id=data.specialization_id,
            license_number=data.license_number,
            display_name=data.display_name,
            created_by=actor_id,
            updated_by=actor_id,
        )
        doctor = await self.doctors.create(doctor)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="doctor",
            resource_id=str(doctor.id),
            details={"license": doctor.license_number},
            ip=ip,
        )
        return doctor

    async def add_schedule(
        self,
        doctor_id: UUID,
        data: DoctorScheduleCreate,
        actor_id: UUID,
        ip: str | None,
    ) -> DoctorSchedule:
        doctor = await self.doctors.get(doctor_id)
        if doctor is None:
            raise NotFoundError("Doctor not found")
        if data.start_time >= data.end_time:
            raise ConflictError("Schedule start must be before end")
        sched = DoctorSchedule(
            doctor_id=doctor_id,
            day_of_week=data.day_of_week,
            start_time=data.start_time,
            end_time=data.end_time,
            created_by=actor_id,
            updated_by=actor_id,
        )
        sched = await self.schedules.create(sched)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="doctor_schedule",
            resource_id=str(sched.id),
            details={"doctor_id": str(doctor_id)},
            ip=ip,
        )
        return sched

    async def list_schedules(self, doctor_id: UUID) -> list[DoctorSchedule]:
        return await self.schedules.list_by_doctor(doctor_id)
