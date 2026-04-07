from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.audit import AuditLog
from app.models.billing import InsuranceProvider, Invoice
from app.repositories.audit_repository import AuditRepository
from app.repositories.billing_repository import InsuranceProviderRepository, InvoiceRepository
from app.repositories.patient_repository import PatientRepository
from app.schemas.billing import InsuranceProviderCreate, InvoiceCreate


class BillingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.providers = InsuranceProviderRepository(session)
        self.invoices = InvoiceRepository(session)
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

    async def create_provider(self, data: InsuranceProviderCreate, actor_id: UUID, ip: str | None) -> InsuranceProvider:
        if await self.providers.get_by_code(data.code) is not None:
            raise ConflictError("Insurance provider code already exists")
        p = InsuranceProvider(
            name=data.name,
            code=data.code,
            contact_phone=data.contact_phone,
            created_by=actor_id,
            updated_by=actor_id,
        )
        p = await self.providers.create(p)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="insurance_provider",
            resource_id=str(p.id),
            details=None,
            ip=ip,
        )
        return p

    async def list_providers(self) -> list[InsuranceProvider]:
        return await self.providers.get_all(limit=500)

    async def create_invoice(self, data: InvoiceCreate, actor_id: UUID, ip: str | None) -> Invoice:
        if await self.patients.get(data.patient_id) is None:
            raise NotFoundError("Patient not found")
        if data.insurance_provider_id is not None and await self.providers.get(data.insurance_provider_id) is None:
            raise NotFoundError("Insurance provider not found")
        inv = Invoice(
            patient_id=data.patient_id,
            insurance_provider_id=data.insurance_provider_id,
            amount=data.amount,
            status=data.status,
            due_at=data.due_at,
            created_by=actor_id,
            updated_by=actor_id,
        )
        inv = await self.invoices.create(inv)
        await self._audit(
            actor_id=actor_id,
            user_id=actor_id,
            action="create",
            resource_type="invoice",
            resource_id=str(inv.id),
            details=None,
            ip=ip,
        )
        return inv

    async def list_invoices_for_patient(self, patient_id: UUID) -> list[Invoice]:
        return await self.invoices.list_by_patient(patient_id)
