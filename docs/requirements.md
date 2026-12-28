# Requirements Analysis — Quick Fix Smart Repair Tracking System

## 1. Business Problem
Quick Fix is a phone and laptop repair shop owned and operated by **Ruwan**, who handles repairs himself and tracks jobs in a manual list. Approximately **40 customers call every day** asking whether their repair is ready. These calls interrupt his repair work, reduce productivity, and delay repairs.

The shop's existing repair list (Tuesday snapshot) also reflects real-world data imperfections:
- Customers with multiple repairs (e.g., **Sara Khan** has Jobs `102` and `106`; **Nimal Perera** has Jobs `101` and `103` under two different phone numbers).
- Missing contact information (e.g., **Amal Silva**, Job `105`, has a missing phone number and an overdue promised date of `Last Friday`).
- Missing status information (e.g., **Sara Khan**, Job `106`, has a missing repair status).

## 2. Proposed Solution
Build **Quick Fix – Smart Repair Tracking System**, a lightweight, database-driven web application that allows customers to independently check their repair status online using their **Job ID** and **registered phone number**—without calling Ruwan.

### Why This Approach?
- **Reliable & deterministic:** Uses structured SQLite data and exact Job ID + phone verification rather than unnecessary AI/LLM guesswork.
- **Privacy-first:** Prevents unauthorized users (e.g., friends or strangers) from viewing someone else's repair details.
- **Handles real-world messy data safely:** Explicitly handles missing phone numbers, missing status values, and customers with multiple jobs.

## 3. Functional Requirements
1. **Customer Tracking Form:** Allow a customer to enter a `Job ID` and `Registered Phone Number` to check repair status.
2. **Two-Factor Lookup Verification:** Verify that both the `Job ID` exists and the submitted `Phone Number` matches the phone number stored on that job.
3. **Status Display:** On successful verification, display the customer's first-party repair details: Job ID, device/repair description, current status, and promised day/date.
4. **Multiple-Job & Ambiguity Handling:**
   - Because lookup requires a specific `Job ID` + `Phone Number`, **Nimal Perera** (`101` vs `103`) and **Sara Khan** (`102` vs `106`) are disambiguated at lookup time.
   - If a customer only has a phone number or enters a mismatched Job ID/phone, never leak other jobs; instead prompt them to verify the exact Job ID on their receipt or contact the shop.
5. **Missing Data Handling:**
   - If a record has a **missing phone number** (e.g., Job `105` — Amal Silva), automated phone verification cannot succeed; return a safe **manual verification fallback** instructing the customer to call or visit the shop with their receipt/ID.
   - If a record has a **missing repair status** (e.g., Job `106` — Sara Khan), display a clear `"Information unavailable — please check back soon or contact the shop"` message rather than crashing or inventing a status.
6. **Unauthorized Access Prevention:**
   - Never allow lookup by customer name alone.
   - Never reveal whether a `Job ID` exists when the phone number is wrong or missing (return a uniform generic verification-failed message).
7. **Health Check Endpoint:** Provide `GET /api/health` to verify backend and database availability.

## 4. Non-Functional Requirements
- **Security & Privacy:** Uniform error responses on failed verification to prevent Job ID enumeration; phone number normalization (trim spaces/hyphens) for usability without weakening security.
- **Usability:** Simple, mobile-responsive UI with clear loading states and friendly error messages.
- **Maintainability:** Clean modular FastAPI + SQLite architecture with Pydantic validation and Pytest coverage.
- **Local Execution:** Easy to run locally with a single command and zero external cloud dependencies.

## 5. Assessment Scenarios Coverage
| Scenario | Input / Situation | Expected System Behavior |
|---|---|---|
| **1. Sara Khan** ("Is my laptop ready?") | Enters Job `102` + Phone `555-0102` | Verified. Returns `Laptop battery`, status `Waiting for part`, promised `Tuesday`. (If she checks Job `106` + `555-0102`, returns `Phone battery`, status `Information unavailable`, promised `Thursday`.) |
| **2. Nimal Perera** ("Can I collect my phone?") | Has two jobs: `101` (`555-0101`, `Phone screen`, `Ready`) and `103` (`555-0103`, `Phone charging port`, `In repair`) | Requires specific `Job ID` + matching phone number so he checks the exact phone repair rather than getting an ambiguous answer. If he enters `101` with `555-0103`, verification fails safely and asks him to check the Job ID/phone on his receipt. |
| **3. Amal Silva** ("You said Friday. Where is my laptop?") | Job `105` has `(missing)` phone number | Automated verification is blocked because no phone number is on file. Returns a safe manual-verification fallback message (without exposing the overdue `In repair` / `Last Friday` record). |
| **4. Sara's friend** ("Can you tell me if Sara's phone is fixed?") | Does not have Sara's registered phone number `555-0102` (or tries name/Job ID without matching phone) | Access denied with a generic verification error; does not confirm whether Job `106` exists or disclose any repair details. |
