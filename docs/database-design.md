# Database Design — Quick Fix Smart Repair Tracking System

## 1. Database Engine
**SQLite** (`quickfix.db`) — chosen for zero-configuration local setup, ACID reliability, and suitability for a single-shop repair list.

## 2. Schema: `repairs` Table

```sql
CREATE TABLE IF NOT EXISTS repairs (
    job_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    phone_number TEXT NULL,
    repair_item TEXT NOT NULL,
    status TEXT NULL,
    promised_for TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### Column Definitions
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `job_id` | `INTEGER` | `PRIMARY KEY` | Unique repair job number from Ruwan's list (e.g., `101`–`106`). |
| `customer_name` | `TEXT` | `NOT NULL` | Customer or business name. Never used as a lookup key. |
| `phone_number` | `TEXT` | `NULL` | Registered contact number. `NULL` when missing (e.g., Job `105`). |
| `repair_item` | `TEXT` | `NOT NULL` | Device and repair description (e.g., `Laptop battery`). |
| `status` | `TEXT` | `NULL` | Current repair status. `NULL` when missing (e.g., Job `106`). |
| `promised_for` | `TEXT` | `NOT NULL` | Promised day/timeframe (e.g., `Monday`, `Last Friday`). |
| `updated_at` | `TEXT` | `NOT NULL` | Timestamp of last record update. |

## 3. Seed Data (Exact Assessment Dataset)
The database initialization seeds the exact 6 records from Page 3 of the Pandyt FDE Intern Assessment PDF (using `INSERT OR IGNORE` so re-runs are idempotent):

| `job_id` | `customer_name` | `phone_number` | `repair_item` | `status` | `promised_for` |
|---|---|---|---|---|---|
| `101` | `Nimal Perera` | `555-0101` | `Phone screen` | `Ready` | `Monday` |
| `102` | `Sara Khan` | `555-0102` | `Laptop battery` | `Waiting for part` | `Tuesday` |
| `103` | `Nimal Perera` | `555-0103` | `Phone charging port` | `In repair` | `Wednesday` |
| `104` | `Lake View Hotel` | `555-0104` | `Tablet screen` | `Ready` | `Monday` |
| `105` | `Amal Silva` | `NULL` *(missing)* | `Laptop keyboard` | `In repair` | `Last Friday` |
| `106` | `Sara Khan` | `555-0102` | `Phone battery` | `NULL` *(missing)* | `Thursday` |

## 4. Data Integrity & Edge-Case Handling
- **Duplicate Names (`Nimal Perera`, `Sara Khan`):** Handled cleanly because `job_id` is the primary key and verification checks `(job_id, normalized_phone_number)`.
- **Missing Phone (`Job 105`):** Stored as `NULL` rather than an empty string or invented number. Verification logic explicitly rejects `NULL` phone records so they cannot be matched by empty input.
- **Missing Status (`Job 106`):** Stored as `NULL` rather than guessing a status. The API maps `NULL` to `"Information unavailable"`.
