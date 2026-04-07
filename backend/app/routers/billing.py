from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_db, role_checker
from app.models.user import User
from app.schemas.billing import InsuranceProviderCreate, InsuranceProviderResponse, InvoiceCreate, InvoiceResponse
from app.services.billing_service import BillingService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/billing", tags=["billing"])


async def get_billing_service(db: AsyncSession = Depends(get_db)) -> BillingService:
    return BillingService(db)


@router.post("/providers", response_model=InsuranceProviderResponse)
async def create_provider(
    body: InsuranceProviderCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: BillingService = Depends(get_billing_service),
) -> InsuranceProviderResponse:
    p = await svc.create_provider(body, current_user.id, get_client_ip(request))
    return InsuranceProviderResponse.model_validate(p)


@router.get("/providers", response_model=list[InsuranceProviderResponse])
async def list_providers(
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: BillingService = Depends(get_billing_service),
) -> list[InsuranceProviderResponse]:
    rows = await svc.list_providers()
    return [InsuranceProviderResponse.model_validate(r) for r in rows]


@router.post("/invoices", response_model=InvoiceResponse)
async def create_invoice(
    body: InvoiceCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: BillingService = Depends(get_billing_service),
) -> InvoiceResponse:
    inv = await svc.create_invoice(body, current_user.id, get_client_ip(request))
    return InvoiceResponse.model_validate(inv)


@router.get("/patients/{patient_id}/invoices", response_model=list[InvoiceResponse])
async def list_invoices(
    patient_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: BillingService = Depends(get_billing_service),
) -> list[InvoiceResponse]:
    rows = await svc.list_invoices_for_patient(patient_id)
    return [InvoiceResponse.model_validate(r) for r in rows]
