from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.audit import AuditLog
from app.models.lab import LabResult, LabTest
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.lab_repository import LabResultRepository, LabTestRepository
from app.repositories.patient_repository import PatientRepository
from app.schemas.lab import LabResultCreate, LabTestCreate


class LabService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.tests = LabTestRepository(session)
        self.results = LabResultRepository(session)
        self.patients = PatientRepository(session)
        self.appointments = AppointmentRepository(session)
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

    async def create_test(self, data: LabTestCreate, actor_id: UUID, ip: str | None) -> LabTest:
        if await self.tests.get_by_code(data.code) is not None:
            raise ConflictError("Lab test code already exists")
        test = LabTest(
            name=data.name,
            code=data.code,
            description=data.description,
            created_by=actor_id,
            updated_by=actor_id,
        )
        test = await self.tests.create(test)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="lab_test",
            resource_id=str(test.id),
            details={"code": test.code},
            ip=ip,
        )
        return test

    async def list_tests(self) -> list[LabTest]:
        return await self.tests.get_all(limit=500)

    async def create_result(self, data: LabResultCreate, actor_id: UUID, ip: str | None) -> LabResult:
        if await self.tests.get(data.lab_test_id) is None:
            raise NotFoundError("Lab test not found")
        if await self.patients.get(data.patient_id) is None:
            raise NotFoundError("Patient not found")
        if data.appointment_id is not None and await self.appointments.get(data.appointment_id) is None:
            raise NotFoundError("Appointment not found")
        res = LabResult(
            lab_test_id=data.lab_test_id,
            patient_id=data.patient_id,
            appointment_id=data.appointment_id,
            result_value=data.result_value,
            unit=data.unit,
            status=data.status,
            ordered_at=data.ordered_at,
            resulted_at=data.resulted_at,
            created_by=actor_id,
            updated_by=actor_id,
        )
        res = await self.results.create(res)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="lab_result",
            resource_id=str(res.id),
            details=None,
            ip=ip,
        )
        return res

    async def list_results_for_patient(self, patient_id: UUID) -> list[LabResult]:
        return await self.results.list_by_patient(patient_id)
