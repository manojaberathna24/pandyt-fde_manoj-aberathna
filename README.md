# Quick Fix — Smart Repair Tracking System

A lightweight, privacy-first web application built for **Pandyt's Forward Deployed Engineer (FDE) Intern Assessment**. It enables Quick Fix repair shop customers to check their phone or laptop repair status online without calling the owner, Ruwan.

## Business Problem
Ruwan owns Quick Fix and performs phone/laptop repairs himself. Approximately **40 customers call every day** to ask whether their repair is ready, interrupting his work. The shop's repair list also contains real-world data imperfections: customers with multiple repairs, missing phone numbers, and missing status values.

## Proposed Solution
A simple, reliable database-driven web portal where customers enter their **Job ID** (from their repair receipt) and **Registered Phone Number**:
- **Two-factor lookup:** Prevents name-only lookups and protects customer privacy.
- **Disambiguation:** Customers with multiple jobs (e.g., Nimal Perera, Sara Khan) verify the exact job they want to check.
- **Safe fallbacks:** Missing phone numbers route to manual shop verification; missing statuses display `"Information unavailable"` rather than guessing.
- **Anti-enumeration:** Failed lookups return a uniform `404` message without revealing whether a Job ID exists.

## Technology Stack
- **Backend:** Python 3.11, FastAPI, Pydantic, Uvicorn
- **Database:** SQLite (`quickfix.db`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Testing:** Pytest, HTTPX / FastAPI `TestClient`

## System Architecture
```text
+-----------------------+        HTTP / JSON         +------------------------+        SQL        +-------------------+
|   Customer Browser    |  ----------------------->  |    FastAPI Backend     |  -------------->  |  SQLite Database  |
| (HTML / CSS / JS UI)  |  <-----------------------  | (Validation & Privacy) |  <--------------  |  (quickfix.db)    |
+-----------------------+                            +------------------------+                   +-------------------+
```

## Project Structure
```text
.
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, lifespan DB init, static frontend mount
│   ├── database.py          # SQLite connection, schema, idempotent 6-record seed
│   ├── models.py            # Phone normalization & verification logic
│   ├── schemas.py           # Pydantic request/response schemas
│   └── routes/
│       ├── __init__.py
│       └── repairs.py       # GET /api/health & POST /api/repairs/track
├── frontend/
│   ├── index.html           # Customer tracking page
│   ├── style.css            # Responsive styling & status badges
│   └── script.js            # Fetch API integration & validation
├── tests/
│   └── test_api.py          # 14 automated Pytest cases
├── docs/
│   ├── requirements.md
│   ├── system-architecture.md
│   ├── database-design.md
│   ├── customer-workflow.md
│   ├── test-results.md
│   └── pdf-submission-guide.md
├── pytest.ini
├── requirements.txt
└── README.md
```

## Installation & Running Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   uvicorn backend.main:app --reload
   ```
3. Open in your browser:
   - **Customer Tracker UI:** `http://127.0.0.1:8000/`
   - **Interactive API Docs (Swagger):** `http://127.0.0.1:8000/docs`

## API Usage
- **`GET /api/health`** — Returns `{"status": "ok", "service": "...", "database": "connected"}`.
- **`POST /api/repairs/track`**
  ```json
  {
    "job_id": 102,
    "phone_number": "555-0102"
  }
  ```

## Running Tests
```bash
pytest -v
```
All **14 automated tests** in `tests/test_api.py` pass (see [docs/test-results.md](docs/test-results.md)).

## Known Limitations
- **No shop-owner admin UI yet:** Ruwan still updates `quickfix.db` (or the underlying list) manually; a simple admin/status-update page is the next logical step.
- **Missing phone records (e.g., Job 105):** Cannot be verified online and must be handled via manual shop verification.
- **No SMS/WhatsApp notifications:** Customers actively pull their status rather than receiving push alerts when status changes to `Ready`.

## Future Improvements
1. **Simple Shop Admin View:** Allow Ruwan to add jobs, update statuses in one click, and flag missing phone numbers at drop-off.
2. **Automated SMS/WhatsApp Alerts:** Notify customers automatically when a job changes to `Ready`.
3. **Receipt QR Code:** Print a QR code on the repair ticket that pre-fills `job_id` in the tracker URL.
