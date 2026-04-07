from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.audit import AuditLog
from app.models.medical_record import MedicalRecord, Medication, Prescription
from app.repositories.audit_repository import AuditRepository
from app.repositories.doctor_repository import DoctorRepository
from app.repositories.medical_record_repository import (
    MedicalRecordRepository,
    MedicationRepository,
    PrescriptionRepository,
)
from app.repositories.patient_repository import PatientRepository
from app.schemas.medical_record import MedicalRecordCreate, MedicationCreate, PrescriptionCreate


class MedicalRecordService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.records = MedicalRecordRepository(session)
        self.prescriptions = PrescriptionRepository(session)
        self.medications = MedicationRepository(session)
        self.patients = PatientRepository(session)
        self.doctors = DoctorRepository(session)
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

    async def create_medication(self, data: MedicationCreate, actor_id: UUID, ip: str | None) -> Medication:
        med = Medication(
            name=data.name,
            generic_name=data.generic_name,
            strength=data.strength,
            created_by=actor_id,
            updated_by=actor_id,
        )
        med = await self.medications.create(med)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="medication",
            resource_id=str(med.id),
            details=None,
            ip=ip,
        )
        return med

    async def list_medications(self) -> list[Medication]:
        return await self.medications.get_all(limit=500)

    async def create_record(self, data: MedicalRecordCreate, actor_id: UUID, ip: str | None) -> MedicalRecord:
        if await self.patients.get(data.patient_id) is None:
            raise NotFoundError("Patient not found")
        if await self.doctors.get(data.doctor_id) is None:
            raise NotFoundError("Doctor not found")
        rec = MedicalRecord(
            patient_id=data.patient_id,
            doctor_id=data.doctor_id,
            visit_date=data.visit_date,
            chief_complaint=data.chief_complaint,
            diagnosis=data.diagnosis,
            notes=data.notes,
            created_by=actor_id,
            updated_by=actor_id,
        )
        rec = await self.records.create(rec)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="medical_record",
            resource_id=str(rec.id),
            details=None,
            ip=ip,
        )
        return rec

    async def list_records_for_patient(self, patient_id: UUID) -> list[MedicalRecord]:
        return await self.records.list_by_patient(patient_id)

    async def add_prescription(
        self,
        medical_record_id: UUID,
        data: PrescriptionCreate,
        actor_id: UUID,
        ip: str | None,
    ) -> Prescription:
        rec = await self.records.get(medical_record_id)
        if rec is None:
            raise NotFoundError("Medical record not found")
        if await self.medications.get(data.medication_id) is None:
            raise NotFoundError("Medication not found")
        rx = Prescription(
            medical_record_id=medical_record_id,
            medication_id=data.medication_id,
            dosage=data.dosage,
            frequency=data.frequency,
            duration_days=data.duration_days,
            created_by=actor_id,
            updated_by=actor_id,
        )
        rx = await self.prescriptions.create(rx)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="prescription",
            resource_id=str(rx.id),
            details={"medical_record_id": str(medical_record_id)},
            ip=ip,
        )
        return rx

    async def list_prescriptions(self, medical_record_id: UUID) -> list[Prescription]:
        return await self.prescriptions.list_by_medical_record(medical_record_id)
