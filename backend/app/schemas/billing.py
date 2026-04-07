from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class InsuranceProviderResponse(BaseModel):
    id: UUID
    name: str
    code: str
    contact_phone: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InvoiceResponse(BaseModel):
    id: UUID
    patient_id: UUID
    insurance_provider_id: UUID | None
    amount: Decimal
    status: str
    due_at: datetime | None
    paid_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InsuranceProviderCreate(BaseModel):
    name: str = Field(max_length=255)
    code: str = Field(max_length=64)
    contact_phone: str | None = Field(default=None, max_length=40)


class InvoiceCreate(BaseModel):
    patient_id: UUID
    insurance_provider_id: UUID | None = None
    amount: Decimal = Field(ge=0)
    status: str = Field(default="open", max_length=40)
    due_at: datetime | None = None
