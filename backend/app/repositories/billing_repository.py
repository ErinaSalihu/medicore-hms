from uuid import UUID

from sqlalchemy import select

from app.models.billing import InsuranceProvider, Invoice
from app.repositories.base import BaseRepository


class InsuranceProviderRepository(BaseRepository[InsuranceProvider]):
    def __init__(self, session) -> None:
        super().__init__(session, InsuranceProvider)

    async def get_by_code(self, code: str) -> InsuranceProvider | None:
        stmt = select(InsuranceProvider).where(InsuranceProvider.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class InvoiceRepository(BaseRepository[Invoice]):
    def __init__(self, session) -> None:
        super().__init__(session, Invoice)

    async def list_by_patient(self, patient_id: UUID) -> list[Invoice]:
        stmt = select(Invoice).where(Invoice.patient_id == patient_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
