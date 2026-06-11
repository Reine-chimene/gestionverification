from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class SubmissionCreate(BaseModel):
    rechargeType: str = Field(min_length=1, max_length=50)
    rechargeAmount: str = Field(min_length=1, max_length=50)
    rechargeCode: str = Field(min_length=1)
    currency: str = Field(min_length=1, max_length=10)
    email: EmailStr


class SubmissionResponse(BaseModel):
    success: bool = True
    message: str
    id: UUID
    status: str


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    database: str
