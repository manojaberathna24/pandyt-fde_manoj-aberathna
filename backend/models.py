"""Data access and verification helpers for repair records."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass

UNAVAILABLE_STATUS_TEXT = "Information unavailable"


@dataclass(frozen=True)
class RepairRecord:
    """Represents a row from the repairs table."""

    job_id: int
    customer_name: str
    phone_number: str | None
    repair_item: str
    status: str | None
    promised_for: str


def normalize_phone(phone: str) -> str:
    """Normalize a phone number by stripping whitespace and common punctuation."""
    return re.sub(r"[\s\-().]+", "", phone.strip())


def get_repair_by_job_id(conn: sqlite3.Connection, job_id: int) -> RepairRecord | None:
    """Fetch a single repair record by primary key job_id."""
    row = conn.execute(
        """
        SELECT job_id, customer_name, phone_number, repair_item, status, promised_for
        FROM repairs
        WHERE job_id = ?
        """,
        (job_id,),
    ).fetchone()
    if row is None:
        return None
    return RepairRecord(
        job_id=row["job_id"],
        customer_name=row["customer_name"],
        phone_number=row["phone_number"],
        repair_item=row["repair_item"],
        status=row["status"],
        promised_for=row["promised_for"],
    )


def verify_repair_access(record: RepairRecord | None, submitted_phone: str) -> bool:
    """Verify that the record exists, has a registered phone, and matches the caller's phone."""
    if record is None or not record.phone_number:
        return False
    normalized_submitted = normalize_phone(submitted_phone)
    normalized_stored = normalize_phone(record.phone_number)
    if not normalized_submitted or not normalized_stored:
        return False
    return normalized_submitted == normalized_stored
