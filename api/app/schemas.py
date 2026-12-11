"""Request and response shapes. These generate the OpenAPI schema the web client is built from."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models import ApplicationStatus


class ApplicationCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    role_title: str = Field(min_length=1, max_length=255)
    posting_url: HttpUrl | None = None
    status: ApplicationStatus = ApplicationStatus.APPLIED
    applied_at: date | None = None
    notes: str | None = Field(default=None, max_length=10_000)


class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company: CompanyRead
    role_title: str
    posting_url: str | None
    current_status: ApplicationStatus
    applied_at: date | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class Health(BaseModel):
    status: str
    database: str
