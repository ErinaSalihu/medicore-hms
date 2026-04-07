from uuid import UUID

from sqlalchemy import select

from app.models.lab import LabResult, LabTest
from app.repositories.base import BaseRepository


class LabTestRepository(BaseRepository[LabTest]):
    def __init__(self, session) -> None:
        super().__init__(session, LabTest)

    async def get_by_code(self, code: str) -> LabTest | None:
        stmt = select(LabTest).where(LabTest.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class LabResultRepository(BaseRepository[LabResult]):
    def __init__(self, session) -> None:
        super().__init__(session, LabResult)

    async def list_by_patient(self, patient_id: UUID) -> list[LabResult]:
        stmt = select(LabResult).where(LabResult.patient_id == patient_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
