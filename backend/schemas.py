"""Pydantic schemas for Quick Fix API requests and responses."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    service: str
    database: str


class TrackRepairRequest(BaseModel):
    """Customer repair tracking request requiring Job ID and registered phone number."""

    job_id: int = Field(..., gt=0, description="Numeric repair Job ID (e.g., 102)")
    phone_number: str = Field(..., min_length=1, max_length=30, description="Registered phone number")

    @field_validator("phone_number")
    @classmethod
    def validate_phone_not_blank(cls, value: str) -> str:
        """Ensure phone_number contains non-whitespace characters."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Phone number cannot be blank.")
        return cleaned


class TrackRepairResponse(BaseModel):
    """Verified repair status response returned to the customer."""

    job_id: int
    customer_name: str
    repair_item: str
    status: str
    status_available: bool
    promised_for: str
    message: str


class ErrorDetail(BaseModel):
    """Uniform privacy-safe error payload."""

    detail: str
    manual_verification_required: bool = True
