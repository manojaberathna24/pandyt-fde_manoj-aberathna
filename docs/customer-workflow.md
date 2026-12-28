# Customer Workflow & Error Handling — Quick Fix

## 1. End-to-End Customer Workflow

```text
[Customer opens Quick Fix Tracker]
          |
          v
[Enters Job ID + Registered Phone Number]
          |
          v
[Frontend validates non-empty inputs & sends POST /api/repairs/track]
          |
          v
[Backend normalizes phone number & queries SQLite by job_id]
          |
          +--> Record not found? ----------------------------+
          |                                                  |
          +--> Record phone_number is NULL (e.g. Amal 105)? -+--> [Uniform 404/403 Safe Error]
          |                                                  |    "Could not verify details. Check Job ID
          +--> Phone number does not match? -----------------+     & phone, or contact shop for manual check."
          |
          v (Job ID exists AND phone_number matches)
[Check repair status field]
          |
          +--> status is NULL (e.g. Sara 106) --> Display "Information unavailable — please check back soon or call the shop."
          |
          +--> status is present --------------> Display Job ID, Device/Repair, Status badge, and Promised day.
```

## 2. Detailed Error Handling & Fallback Scenarios

### Scenario A: Invalid Input Format
- **Trigger:** Empty Job ID, non-numeric Job ID, or empty phone number.
- **Handling:** Frontend inline validation prevents unnecessary requests; backend Pydantic validation returns `422` if called directly.

### Scenario B: Wrong Job ID or Wrong Phone Number (Including Unauthorized Friend)
- **Trigger:** Sara's friend enters Job `106` with a wrong phone number, or tries to look up Sara without her phone number.
- **Handling:** Backend returns a uniform verification failure message without confirming whether Job `106` exists. No repair details are disclosed.

### Scenario C: Duplicate Customer Names / Multiple Repairs (Nimal & Sara)
- **Trigger:** Nimal Perera has two phone repairs (`101` with `555-0101` and `103` with `555-0103`). Sara Khan has two repairs (`102` Laptop battery and `106` Phone battery, both under `555-0102`).
- **Handling:** Because both `Job ID` and `Registered Phone Number` are required, the system uniquely identifies the exact repair job requested. If Nimal enters the wrong Job ID for his phone number, he receives the safe verification failure message reminding him to check the Job ID on his repair ticket.

### Scenario D: Missing Phone Number (Amal Silva — Job 105)
- **Trigger:** Amal enters Job `105` and any phone number.
- **Handling:** Since `phone_number` is `NULL` in the database, automated verification cannot confirm his identity. The system returns the uniform safe fallback message directing him to contact or visit Quick Fix for manual verification—preventing unauthorized access while acknowledging the limitation safely.

### Scenario E: Missing Repair Status (Sara Khan — Job 106)
- **Trigger:** Sara enters Job `106` and `555-0102`.
- **Handling:** Verification succeeds, and the UI displays her repair item (`Phone battery`) and promised day (`Thursday`), with status shown clearly as `"Information unavailable"` and a note to check back later or contact the shop.

### Scenario F: Backend / Network Unavailable
- **Trigger:** Server is down or unreachable.
- **Handling:** Frontend catches network errors, clears the loading state, and displays a friendly message asking the customer to try again or call the shop.
