# System Architecture — Quick Fix Smart Repair Tracking System

## 1. High-Level Architecture
The system uses a simple, reliable 3-tier local web architecture:

```text
+-----------------------+        HTTP / JSON         +------------------------+        SQL        +-------------------+
|   Customer Browser    |  ----------------------->  |    FastAPI Backend     |  -------------->  |  SQLite Database  |
| (HTML / CSS / JS UI)  |  <-----------------------  | (Validation & Privacy) |  <--------------  |  (quickfix.db)    |
+-----------------------+                            +------------------------+                   +-------------------+
```

- **Presentation Layer (`frontend/`):** Static HTML, CSS, and Vanilla JavaScript served either by FastAPI or opened locally, communicating with the backend via `fetch()` REST calls.
- **Application Layer (`backend/`):** Python + FastAPI handling input validation (Pydantic), phone number normalization, privacy-preserving verification rules, and structured JSON responses.
- **Data Layer (`quickfix.db`):** SQLite database storing the `repairs` table, initialized and seeded idempotently with the 6 assessment records on startup.

## 2. API Endpoint Requirements

### `GET /api/health`
- **Purpose:** Verify the API service and SQLite connection are operational.
- **Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "Quick Fix Repair Tracker"
}
```

### `POST /api/repairs/track`
- **Purpose:** Look up a single repair record after verifying `job_id` and `phone_number`.
- **Request Body (`application/json`):**
```json
{
  "job_id": 102,
  "phone_number": "555-0102"
}
```
- **Validation Rules:**
  - `job_id`: Required positive integer.
  - `phone_number`: Required non-empty string (trimmed; spaces/dashes normalized during comparison).
- **Responses:**
  - **`200 OK` (Verified):** Returns repair details (`job_id`, `customer_name`, `repair_item`, `status`, `promised_for`, `status_available`). If `status` is missing in DB (`Job 106`), `status` is returned as `"Information unavailable"` and `status_available: false`.
  - **`403 Forbidden` or `404 Not Found` (Unified Verification Failure):** Returned when `job_id` does not exist, `phone_number` does not match, or `phone_number` is missing in DB (`Job 105`).
    - *Privacy rule:* Use a **uniform response** for non-existent Job IDs, wrong phone numbers, and missing phone numbers—or a safe manual-verification message—so an attacker cannot enumerate valid Job IDs or infer whether a missing-phone record belongs to a specific person.
    - Specifically:
      - If `job_id` is not found OR `phone_number` does not match OR `phone_number` is missing on the record: return `404` (or `403`) with a safe message:
        `"We could not verify those repair details. Please double-check your Job ID and registered phone number, or contact Quick Fix directly for manual verification."`
      - Note: We can include a generic `manual_verification_required: true` hint without leaking whether the Job ID itself exists.
  - **`422 Unprocessable Entity`:** Automatic FastAPI/Pydantic validation error for malformed input (e.g., non-numeric `job_id`, empty `phone_number`).

## 3. Customer Verification & Privacy Rules
1. **No Name-Only Lookup:** The API does not accept `customer_name` as a lookup key.
2. **Exact Pair Verification:** Both `job_id` AND matching `phone_number` are required.
3. **No Enumeration:** Failed lookups return the exact same HTTP status and message regardless of whether the `job_id` doesn't exist, the phone number is wrong, or the phone number is missing on file.
4. **No Cross-Customer Leakage:** Only the single matched `job_id` record is returned—never other jobs belonging to the same phone number or name.
5. **Missing Data Safety:**
   - Missing `phone_number` (`Job 105`): Cannot be verified online; safely routed to manual shop verification.
   - Missing `status` (`Job 106`): Displayed as `"Information unavailable"` instead of `null` or a guessed status.

## 4. Planned Project Structure
```text
pandyt-fde-quick-fix/  (or workspace root)
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routes/
│       ├── __init__.py
│       └── repairs.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
│   └── test_api.py
├── docs/
│   ├── requirements.md
│   ├── system-architecture.md
│   ├── database-design.md
│   ├── customer-workflow.md
│   └── test-results.md
├── README.md
└── requirements.txt
```
