from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.dependencies import get_client_ip, get_db, role_checker
from app.models.user import User
from app.schemas.lab import LabResultCreate, LabResultResponse, LabTestCreate, LabTestResponse
from app.services.lab_service import LabService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/labs", tags=["labs"])


async def get_lab_service(db: AsyncSession = Depends(get_db)) -> LabService:
    return LabService(db)


@router.post("/tests", response_model=LabTestResponse)
async def create_test(
    body: LabTestCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff")),
    svc: LabService = Depends(get_lab_service),
) -> LabTestResponse:
    t = await svc.create_test(body, current_user.id, get_client_ip(request))
    return LabTestResponse.model_validate(t)


@router.get("/tests", response_model=list[LabTestResponse])
async def list_tests(
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: LabService = Depends(get_lab_service),
) -> list[LabTestResponse]:
    rows = await svc.list_tests()
    return [LabTestResponse.model_validate(r) for r in rows]


@router.post("/results", response_model=LabResultResponse)
async def create_result(
    body: LabResultCreate,
    request: Request,
    current_user: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: LabService = Depends(get_lab_service),
) -> LabResultResponse:
    r = await svc.create_result(body, current_user.id, get_client_ip(request))
    return LabResultResponse.model_validate(r)


@router.get("/patients/{patient_id}/results", response_model=list[LabResultResponse])
async def list_results(
    patient_id: UUID,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    svc: LabService = Depends(get_lab_service),
) -> list[LabResultResponse]:
    rows = await svc.list_results_for_patient(patient_id)
    return [LabResultResponse.model_validate(r) for r in rows]
