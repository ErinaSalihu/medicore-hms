from uuid import UUID

from sqlalchemy import select

from app.models.medical_record import MedicalRecord, Medication, Prescription
from app.repositories.base import BaseRepository


class MedicalRecordRepository(BaseRepository[MedicalRecord]):
    def __init__(self, session) -> None:
        super().__init__(session, MedicalRecord)

    async def list_by_patient(self, patient_id: UUID) -> list[MedicalRecord]:
        stmt = (
            select(MedicalRecord)
            .where(MedicalRecord.patient_id == patient_id)
            .order_by(MedicalRecord.visit_date.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class PrescriptionRepository(BaseRepository[Prescription]):
    def __init__(self, session) -> None:
        super().__init__(session, Prescription)

    async def list_by_medical_record(self, medical_record_id: UUID) -> list[Prescription]:
        stmt = select(Prescription).where(Prescription.medical_record_id == medical_record_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class MedicationRepository(BaseRepository[Medication]):
    def __init__(self, session) -> None:
        super().__init__(session, Medication)
