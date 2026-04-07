from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.audit import AuditLog
from app.models.patient import Patient
from app.repositories.audit_repository import AuditRepository
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.patients = PatientRepository(session)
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

    async def list_patients(self, skip: int, limit: int, q: str | None) -> list[Patient]:
        return await self.patients.search(skip=skip, limit=limit, q=q)

    async def get_patient(self, patient_id: UUID) -> Patient:
        p = await self.patients.get(patient_id)
        if p is None:
            raise NotFoundError("Patient not found")
        return p

    async def create_patient(self, data: PatientCreate, actor_id: UUID, ip: str | None) -> Patient:
        if await self.patients.get_by_mrn(data.medical_record_number) is not None:
            raise ConflictError("Medical record number already exists")
        patient = Patient(
            medical_record_number=data.medical_record_number,
            first_name=data.first_name,
            last_name=data.last_name,
            date_of_birth=data.date_of_birth,
            gender=data.gender,
            phone=data.phone,
            email=str(data.email) if data.email else None,
            address_line1=data.address_line1,
            address_line2=data.address_line2,
            city=data.city,
            region=data.region,
            postal_code=data.postal_code,
            country=data.country,
            created_by=actor_id,
            updated_by=actor_id,
        )
        patient = await self.patients.create(patient)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="patient",
            resource_id=str(patient.id),
            details={"mrn": patient.medical_record_number},
            ip=ip,
        )
        return patient

    async def update_patient(
        self,
        patient_id: UUID,
        data: PatientUpdate,
        actor_id: UUID,
        ip: str | None,
    ) -> Patient:
        patient = await self.patients.get(patient_id)
        if patient is None:
            raise NotFoundError("Patient not found")
        for field in (
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
            "phone",
            "email",
            "address_line1",
            "address_line2",
            "city",
            "region",
            "postal_code",
            "country",
        ):
            val = getattr(data, field)
            if val is None:
                continue
            if field == "email":
                patient.email = str(val)
            else:
                setattr(patient, field, val)
        patient.updated_by = actor_id
        patient = await self.patients.update(patient)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="update",
            resource_type="patient",
            resource_id=str(patient.id),
            details=None,
            ip=ip,
        )
        return patient

    async def delete_patient(self, patient_id: UUID, actor_id: UUID, ip: str | None) -> None:
        patient = await self.patients.get(patient_id)
        if patient is None:
            raise NotFoundError("Patient not found")
        await self.patients.delete(patient)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="delete",
            resource_type="patient",
            resource_id=str(patient_id),
            details=None,
            ip=ip,
        )
