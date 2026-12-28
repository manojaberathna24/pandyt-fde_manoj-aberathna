"""SQLite database initialization and seed data for Quick Fix."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "quickfix.db"

SEED_REPAIRS: list[tuple[int, str, str | None, str, str | None, str]] = [
    (101, "Nimal Perera", "555-0101", "Phone screen", "Ready", "Monday"),
    (102, "Sara Khan", "555-0102", "Laptop battery", "Waiting for part", "Tuesday"),
    (103, "Nimal Perera", "555-0103", "Phone charging port", "In repair", "Wednesday"),
    (104, "Lake View Hotel", "555-0104", "Tablet screen", "Ready", "Monday"),
    (105, "Amal Silva", None, "Laptop keyboard", "In repair", "Last Friday"),
    (106, "Sara Khan", "555-0102", "Phone battery", None, "Thursday"),
]


def get_db_path() -> Path:
    """Return the configured SQLite database path."""
    override = os.getenv("QUICKFIX_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with row_factory set to sqlite3.Row."""
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the repairs table and seed the initial assessment records idempotently."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS repairs (
                    job_id INTEGER PRIMARY KEY,
                    customer_name TEXT NOT NULL,
                    phone_number TEXT NULL,
                    repair_item TEXT NOT NULL,
                    status TEXT NULL,
                    promised_for TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.executemany(
                """
                INSERT OR IGNORE INTO repairs (
                    job_id, customer_name, phone_number, repair_item, status, promised_for
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                SEED_REPAIRS,
            )
    finally:
        conn.close()
