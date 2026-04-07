from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies import get_db, role_checker
from app.models.user import User
from app.services.ml_service import MLService
from app.services.report_service import ReportService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/reports", tags=["reports"])


class RiskPredictionRequest(BaseModel):
    features: list[float] = Field(min_length=1)


async def get_report_service(db: AsyncSession = Depends(get_db)) -> ReportService:
    return ReportService(db)


def get_ml_service() -> MLService:
    return MLService()


@router.get("/summary")
async def summary(
    _: User = Depends(role_checker("admin", "staff")),
    svc: ReportService = Depends(get_report_service),
) -> dict[str, int]:
    return await svc.summary_counts()


@router.post("/risk-prediction")
async def risk_prediction(
    body: RiskPredictionRequest,
    _: User = Depends(role_checker("admin", "staff", "doctor")),
    ml: MLService = Depends(get_ml_service),
) -> dict:
    return ml.predict_readmission_risk(body.features)
