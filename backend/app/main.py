from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import import_all_models
from app.routers import (
    appointments,
    auth,
    billing,
    doctors,
    labs,
    medical_records,
    notifications,
    patients,
    reports,
    users,
)
from app.websockets.handlers import router as ws_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    import_all_models()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origin_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_v1 = APIRouter(prefix="/api/v1")
api_v1.include_router(auth.router)
api_v1.include_router(patients.router)
api_v1.include_router(users.router)
api_v1.include_router(appointments.router)
api_v1.include_router(doctors.router)
api_v1.include_router(labs.router)
api_v1.include_router(billing.router)
api_v1.include_router(medical_records.router)
api_v1.include_router(notifications.router)
api_v1.include_router(reports.router)

app.include_router(api_v1)
app.include_router(ws_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
