from datetime import datetime
from uuid import UUID

from sqlalchemy import select, text

from app.models.appointment import Appointment
from app.repositories.base import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):
    def __init__(self, session) -> None:
        super().__init__(session, Appointment)

    async def list_overlapping_for_doctor(
        self,
        doctor_id: UUID,
        window_start: datetime,
        window_end: datetime,
        exclude_appointment_id: UUID | None,
    ) -> list[Appointment]:
        cond_end_after_start = text(
            "appointments.scheduled_at + (appointments.duration_minutes || ' minutes')::interval "
            "> :window_start"
        ).bindparams(window_start=window_start)
        stmt = select(Appointment).where(
            Appointment.doctor_id == doctor_id,
            Appointment.status != "cancelled",
            Appointment.scheduled_at < window_end,
            cond_end_after_start,
        )
        if exclude_appointment_id is not None:
            stmt = stmt.where(Appointment.id != exclude_appointment_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
