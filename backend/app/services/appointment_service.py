from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.appointment import Appointment
from app.models.audit import AuditLog
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.doctor_repository import DoctorRepository, DoctorScheduleRepository, RoomRepository
from app.repositories.patient_repository import PatientRepository
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate


class AppointmentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.appointments = AppointmentRepository(session)
        self.patients = PatientRepository(session)
        self.doctors = DoctorRepository(session)
        self.rooms = RoomRepository(session)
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

    def _within_scheduled_hours(
        self,
        scheduled_at: datetime,
        schedules: list,
    ) -> bool:
        if not schedules:
            return True
        local = scheduled_at
        if local.tzinfo is None:
            local = local.replace(tzinfo=timezone.utc)
        dow = local.weekday()
        t = local.time()
        for s in schedules:
            if s.day_of_week != dow:
                continue
            st = s.start_time
            et = s.end_time
            if st <= t <= et:
                return True
        return False

    async def create_appointment(self, data: AppointmentCreate, actor_id: UUID, ip: str | None) -> Appointment:
        if await self.patients.get(data.patient_id) is None:
            raise NotFoundError("Patient not found")
        doctor = await self.doctors.get(data.doctor_id)
        if doctor is None:
            raise NotFoundError("Doctor not found")
        if data.room_id is not None and await self.rooms.get(data.room_id) is None:
            raise NotFoundError("Room not found")
        start = data.scheduled_at
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
        end = start + timedelta(minutes=data.duration_minutes)
        doctor_schedules = await self.schedules.list_by_doctor(data.doctor_id)
        if doctor_schedules and not self._within_scheduled_hours(start, doctor_schedules):
            raise ConflictError("Appointment outside doctor scheduled hours")
        overlaps = await self.appointments.list_overlapping_for_doctor(
            data.doctor_id,
            start,
            end,
            None,
        )
        if overlaps:
            raise ConflictError("Doctor has a conflicting appointment")
        appt = Appointment(
            patient_id=data.patient_id,
            doctor_id=data.doctor_id,
            room_id=data.room_id,
            scheduled_at=start,
            duration_minutes=data.duration_minutes,
            status=data.status,
            created_by=actor_id,
            updated_by=actor_id,
        )
        appt = await self.appointments.create(appt)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="appointment",
            resource_id=str(appt.id),
            details=None,
            ip=ip,
        )
        return appt

    async def list_appointments(self, skip: int, limit: int) -> list[Appointment]:
        return await self.appointments.get_all(skip=skip, limit=limit)

    async def get_appointment(self, appointment_id: UUID) -> Appointment:
        a = await self.appointments.get(appointment_id)
        if a is None:
            raise NotFoundError("Appointment not found")
        return a

    async def update_appointment(
        self,
        appointment_id: UUID,
        data: AppointmentUpdate,
        actor_id: UUID,
        ip: str | None,
    ) -> Appointment:
        appt = await self.appointments.get(appointment_id)
        if appt is None:
            raise NotFoundError("Appointment not found")
        start = data.scheduled_at or appt.scheduled_at
        duration = data.duration_minutes if data.duration_minutes is not None else appt.duration_minutes
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
        end = start + timedelta(minutes=duration)
        if data.room_id is not None:
            if await self.rooms.get(data.room_id) is None:
                raise NotFoundError("Room not found")
            appt.room_id = data.room_id
        if data.scheduled_at is not None:
            appt.scheduled_at = start
        if data.duration_minutes is not None:
            appt.duration_minutes = data.duration_minutes
        if data.status is not None:
            appt.status = data.status
        doctor_schedules = await self.schedules.list_by_doctor(appt.doctor_id)
        if doctor_schedules and not self._within_scheduled_hours(start, doctor_schedules):
            raise ConflictError("Appointment outside doctor scheduled hours")
        overlaps = await self.appointments.list_overlapping_for_doctor(
            appt.doctor_id,
            start,
            end,
            appt.id,
        )
        if overlaps:
            raise ConflictError("Doctor has a conflicting appointment")
        appt.updated_by = actor_id
        appt = await self.appointments.update(appt)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="update",
            resource_type="appointment",
            resource_id=str(appt.id),
            details=None,
            ip=ip,
        )
        return appt

    async def delete_appointment(self, appointment_id: UUID, actor_id: UUID, ip: str | None) -> None:
        appt = await self.appointments.get(appointment_id)
        if appt is None:
            raise NotFoundError("Appointment not found")
        await self.appointments.delete(appt)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="delete",
            resource_type="appointment",
            resource_id=str(appointment_id),
            details=None,
            ip=ip,
        )
