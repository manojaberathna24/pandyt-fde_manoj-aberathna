# Pandyt FDE Intern Assessment — PDF Submission Guide

Use these notes to fill in **Pages 5–10** of `Pandyt FDE Intern Assessment.pdf` quickly and accurately.

---

## Page 5 — Plan: Tell us your idea

### What is the real problem, and how would you solve it?
> Ruwan gets interrupted ~40 times a day by customers calling to ask if their repair is ready, because they have no way to check progress on their own. At the same time, his repair list has real-world gaps (duplicate customer names, missing phone numbers, and missing statuses).
>
> My solution is **Quick Fix**, a simple self-service web tracker. At drop-off, the customer receives a Job ID on their receipt. Instead of calling Ruwan, they open the Quick Fix page, enter their **Job ID + registered phone number**, and immediately see their repair status.

### Why did you choose this idea? Did you think of any other ideas?
> I chose a simple web lookup (FastAPI + SQLite + HTML/JS) because it is deterministic, easy for customers to use on any phone, requires no external messaging accounts, and lets us strictly verify `Job ID + phone number` so nobody can see another customer's repair.
>
> Other ideas considered:
> 1. **WhatsApp/SMS auto-reply bot** — great for convenience, but requires paid APIs/webhooks and still needs the same verification logic underneath.
> 2. **Shared Google Sheet** — fast to set up, but unsafe because customers could see each other's names, phone numbers, and repairs.

---

## Page 6 — Plan: Show us how it works

### How does your solution work, step by step?
> 1. Customer opens the Quick Fix Repair Tracker web page and enters their **Job ID** and **registered phone number**.
> 2. The backend normalizes the phone number and looks up the exact `job_id` in SQLite.
> 3. **Verification:** If the Job ID does not exist, the phone number does not match, or the phone number is missing in the database (like Amal's Job 105), the API returns the exact same safe error asking the customer to double-check their receipt or contact the shop for manual verification.
> 4. **Display:** Once verified, the customer sees only that specific job's device, status (`Ready`, `Waiting for part`, `In repair`, or `Information unavailable` if missing), and promised day.

### What did you prove, and how?
> I built and tested the working full-stack application (`backend/`, `frontend/`, SQLite `quickfix.db`, and 14 passing Pytest cases):
> - **Sara Khan (`102`, `555-0102`)**: Verified -> shows `Laptop battery`, `Waiting for part`, promised `Tuesday`. (Checking `106` shows `Phone battery`, `Information unavailable`, promised `Thursday`.)
> - **Nimal Perera (`101` / `555-0101` and `103` / `555-0103`)**: Disambiguated by Job ID + phone pair -> `101` shows `Ready`, `103` shows `In repair`.
> - **Amal Silva (`105`, missing phone)**: Blocked from automated lookup -> receives safe manual verification fallback without exposing his overdue record.
> - **Sara's friend (`106`, wrong phone)**: Denied with the same generic `404` response as an unknown Job ID (no data or Job ID existence leaked).
>
> **What does not work yet:** Ruwan does not have an admin UI to update statuses or add new jobs from the browser yet (currently handled at the DB level).

---

## Page 7 — About You: Helping and creating

### A customer cannot use your solution. He calls the shop, and he is upset. What do you do?
> **What I would say:** Stay calm, apologize for the frustration, and immediately help him manually ("I'm sorry the tracker didn't work for you—let me check your repair right now"). Verify his identity by asking for his name, device details, or receipt number, and give him an honest update (and if it's delayed like Amal's, explain why and give a realistic new time).
>
> **What I would change afterwards:** Check *why* he couldn't use it—for example, if his phone number was missing on the receipt (like Job 105), make "phone number + Job ID" a mandatory check at drop-off; if the wording was confusing, simplify the form error message and add a clearer receipt example.

### How could you make waiting for a repair feel better, without writing any code?
> 1. **A clear repair receipt card at drop-off** showing the Job ID, realistic pickup day, and a QR code/link to the tracker—plus a polite note: *"Check status anytime online!"*
> 2. **A simple whiteboard/window sign** or pre-written SMS template sent at the end of the day for delayed parts so customers hear from Ruwan before they feel the need to call.
>
> **Try first:** The **drop-off receipt card** with the Job ID and realistic pickup expectation, because it prevents confusion from minute one and costs almost nothing.

---

## Page 8 — About You: Learning and next steps

### Tell us about something you taught yourself. What did you do when you got stuck?
> *(Write a short, true 3–5 sentence story from your own experience—for example, learning Python/FastAPI, debugging a tricky project, or even a non-coding skill like cooking or a sport. Explain what you tried when you got stuck and how you got unstuck.)*

### What would you do next if you had more time?
> 1. Build a **simple password-protected Admin Dashboard** so Ruwan can add new repairs and update statuses in one click.
> 2. Add **proactive SMS/WhatsApp notifications** when a repair status changes to `Ready` or gets delayed.
> 3. Print a **QR code on receipts** that pre-fills the customer's Job ID automatically.

---

## Page 9 — AI Log

| AI tool | What you used it for | What you asked it | What you changed | How you checked it |
|---|---|---|---|---|
| ChatGPT | Breaking the assignment into a 4-phase plan | Help structure a phased plan for the Pandyt FDE assessment | Adapted the plan to match the exact 6 PDF records and 1-hour timeline | Cross-checked against every page of the assessment PDF |
| Antigravity | Designing docs, FastAPI backend, SQLite seed, HTML/JS frontend, and Pytest suite | Implement Phase 1–4 step by step with strict privacy & missing-data handling | Added `pytest.ini` so `pytest` resolves `backend` cleanly; kept uniform `404` responses to block Job ID enumeration | Ran `pytest -v` (14/14 passed) and verified all 4 PDF scenarios + `/docs` |

---

## Page 10 — Submission Checklist
- [ ] Fill in Pages 5–9 of `Pandyt FDE Intern Assessment.pdf` and **save** (re-open to verify answers saved).
- [ ] Include `README.md`, `backend/`, `frontend/`, `tests/`, `docs/`, `requirements.txt`, `pytest.ini`.
- [ ] Include the 4 scenario responses (documented in `docs/test-results.md` and `docs/pdf-submission-guide.md`).
- [ ] Push to a private GitHub repo (`pandyt-fde-yourname`) or zip the folder (`pandyt-fde-yourname.zip`) and test any link in a private browser window.
