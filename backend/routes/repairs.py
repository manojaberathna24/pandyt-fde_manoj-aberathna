"""Repair tracking and health check routes."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator

from fastapi import APIRouter, Depends, HTTPException, status

from backend.database import get_connection
from backend.models import UNAVAILABLE_STATUS_TEXT, get_repair_by_job_id, verify_repair_access
from backend.schemas import ErrorDetail, HealthResponse, TrackRepairRequest, TrackRepairResponse

router = APIRouter(prefix="/api", tags=["repairs"])

UNIFORM_VERIFICATION_ERROR = (
    "We could not verify those repair details. Please double-check your Job ID "
    "and registered phone number, or contact Quick Fix directly for manual verification."
)


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """Yield a SQLite connection per request and close it afterwards."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


@router.get("/health", response_model=HealthResponse)
def health_check(conn: sqlite3.Connection = Depends(get_db)) -> HealthResponse:
    """Verify API and SQLite database connectivity."""
    conn.execute("SELECT 1").fetchone()
    return HealthResponse(
        status="ok",
        service="Quick Fix Smart Repair Tracking System",
        database="connected",
    )


@router.post(
    "/repairs/track",
    response_model=TrackRepairResponse,
    responses={
        404: {"model": ErrorDetail, "description": "Verification failed or missing contact info"},
    },
)
def track_repair(
    payload: TrackRepairRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> TrackRepairResponse:
    """Look up a single repair job after verifying Job ID and registered phone number."""
    record = get_repair_by_job_id(conn, payload.job_id)
    if not verify_repair_access(record, payload.phone_number):
        # Uniform response prevents Job ID enumeration and hides missing-phone records.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": UNIFORM_VERIFICATION_ERROR,
                "manual_verification_required": True,
            },
        )

    assert record is not None
    status_available = bool(record.status and record.status.strip())
    display_status = record.status.strip() if status_available and record.status else UNAVAILABLE_STATUS_TEXT

    if not status_available:
        message = (
            "Your repair record is verified, but the current status is not yet updated. "
            "Please check back later or contact Quick Fix."
        )
    elif display_status.lower() == "ready":
        message = "Good news! Your repair is ready for collection."
    else:
        message = f"Current status: {display_status}."

    return TrackRepairResponse(
        job_id=record.job_id,
        customer_name=record.customer_name,
        repair_item=record.repair_item,
        status=display_status,
        status_available=status_available,
        promised_for=record.promised_for,
        message=message,
    )
