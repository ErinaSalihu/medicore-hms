from uuid import UUID

from sqlalchemy import or_, select

from app.models.patient import Patient
from app.repositories.base import BaseRepository


class PatientRepository(BaseRepository[Patient]):
    def __init__(self, session) -> None:
        super().__init__(session, Patient)

    async def search(
        self,
        skip: int,
        limit: int,
        q: str | None,
    ) -> list[Patient]:
        stmt = select(Patient).offset(skip).limit(limit)
        if q:
            pattern = f"%{q}%"
            stmt = stmt.where(
                or_(
                    Patient.first_name.ilike(pattern),
                    Patient.last_name.ilike(pattern),
                    Patient.medical_record_number.ilike(pattern),
                    Patient.email.ilike(pattern),
                )
            )
        stmt = stmt.order_by(Patient.last_name, Patient.first_name)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_mrn(self, mrn: str) -> Patient | None:
        stmt = select(Patient).where(Patient.medical_record_number == mrn)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
