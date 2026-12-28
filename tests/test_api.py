"""Automated API, database, and security tests for Quick Fix."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.database import get_connection, init_db
from backend.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_quickfix.db"
    monkeypatch.setenv("QUICKFIX_DB_PATH", str(db_file))
    init_db()
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_database_seeded_with_six_records(client: TestClient) -> None:
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM repairs").fetchone()[0]
        assert count == 6
    finally:
        conn.close()


def test_sara_khan_laptop_status(client: TestClient) -> None:
    """Scenario 1: Sara Khan asks whether her laptop (Job 102) is ready."""
    response = client.post(
        "/api/repairs/track",
        json={"job_id": 102, "phone_number": "555-0102"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == 102
    assert data["customer_name"] == "Sara Khan"
    assert data["repair_item"] == "Laptop battery"
    assert data["status"] == "Waiting for part"
    assert data["status_available"] is True
    assert data["promised_for"] == "Tuesday"


def test_sara_khan_phone_missing_status(client: TestClient) -> None:
    """Sara Khan's second record (Job 106) has a missing status."""
    response = client.post(
        "/api/repairs/track",
        json={"job_id": 106, "phone_number": "555-0102"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == 106
    assert data["repair_item"] == "Phone battery"
    assert data["status"] == "Information unavailable"
    assert data["status_available"] is False
    assert data["promised_for"] == "Thursday"


def test_nimal_perera_disambiguated_jobs(client: TestClient) -> None:
    """Scenario 2: Nimal Perera has two phone repairs under different Job IDs and phones."""
    res_101 = client.post(
        "/api/repairs/track",
        json={"job_id": 101, "phone_number": "555-0101"},
    )
    assert res_101.status_code == 200
    assert res_101.json()["repair_item"] == "Phone screen"
    assert res_101.json()["status"] == "Ready"

    res_103 = client.post(
        "/api/repairs/track",
        json={"job_id": 103, "phone_number": "555-0103"},
    )
    assert res_103.status_code == 200
    assert res_103.json()["repair_item"] == "Phone charging port"
    assert res_103.json()["status"] == "In repair"

    # Mismatched phone/job pair must fail safely without leaking either record.
    mismatch = client.post(
        "/api/repairs/track",
        json={"job_id": 101, "phone_number": "555-0103"},
    )
    assert mismatch.status_code == 404
    assert mismatch.json()["detail"]["manual_verification_required"] is True


def test_amal_silva_missing_phone_fallback(client: TestClient) -> None:
    """Scenario 3: Amal Silva (Job 105) has no phone on file and must trigger manual fallback."""
    response = client.post(
        "/api/repairs/track",
        json={"job_id": 105, "phone_number": "555-0105"},
    )
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["manual_verification_required"] is True
    assert "Laptop keyboard" not in detail["message"]
    assert "Last Friday" not in detail["message"]


def test_sara_friend_unauthorized_and_anti_enumeration(client: TestClient) -> None:
    """Scenario 4: Unauthorized friend gets the exact same 404 payload as a non-existent Job ID."""
    friend_attempt = client.post(
        "/api/repairs/track",
        json={"job_id": 106, "phone_number": "555-9999"},
    )
    unknown_job = client.post(
        "/api/repairs/track",
        json={"job_id": 999, "phone_number": "555-9999"},
    )
    assert friend_attempt.status_code == 404
    assert unknown_job.status_code == 404
    assert friend_attempt.json() == unknown_job.json()


def test_phone_normalization(client: TestClient) -> None:
    """Spaces or missing hyphens in phone input should still match normalized DB numbers."""
    response = client.post(
        "/api/repairs/track",
        json={"job_id": 104, "phone_number": " 555 0104 "},
    )
    assert response.status_code == 200
    assert response.json()["customer_name"] == "Lake View Hotel"
    assert response.json()["status"] == "Ready"


@pytest.mark.parametrize(
    "payload",
    [
        {"job_id": 0, "phone_number": "555-0101"},
        {"job_id": -5, "phone_number": "555-0101"},
        {"job_id": "abc", "phone_number": "555-0101"},
        {"job_id": 101, "phone_number": "   "},
        {"job_id": 101},
    ],
)
def test_invalid_inputs_return_422(client: TestClient, payload: dict) -> None:
    response = client.post("/api/repairs/track", json=payload)
    assert response.status_code == 422


def test_frontend_assets_served(client: TestClient) -> None:
    assert client.get("/").status_code == 200
    assert client.get("/style.css").status_code == 200
    assert client.get("/script.js").status_code == 200
