from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class AppointmentCreate(BaseModel):
    patient_id: UUID
    doctor_id: UUID
    room_id: UUID | None = None
    scheduled_at: datetime
    duration_minutes: int = Field(default=30, ge=5, le=480)
    status: str = Field(default="scheduled", max_length=40)


class AppointmentUpdate(BaseModel):
    room_id: UUID | None = None
    scheduled_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=5, le=480)
    status: str | None = Field(default=None, max_length=40)


class AppointmentResponse(BaseModel):
    id: UUID
    patient_id: UUID
    doctor_id: UUID
    room_id: UUID | None
    scheduled_at: datetime
    duration_minutes: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
