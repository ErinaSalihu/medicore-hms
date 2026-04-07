from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.patient_repository import PatientRepository
from app.repositories.user_repository import UserRepository


class ReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.patients = PatientRepository(session)
        self.appointments = AppointmentRepository(session)
        self.users = UserRepository(session)

    async def summary_counts(self) -> dict[str, int]:
        # just table counts for now; real reports would query date ranges etc.
        return {
            "patients": await self.patients.count_all(),
            "appointments": await self.appointments.count_all(),
            "users": await self.users.count_all(),
        }
