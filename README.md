Faridabad District Court Case Data Fetcher

Court Chosen
Faridabad District Court (Haryana) — public portal via eCourts:
https://services.ecourts.gov.in/ecourtindia_v6/

Features
- Search by case type, number, and filing year.
- Fetch public case metadata from the eCourts portal.
- Display petitioner/respondent, filing date, next hearing date.
- Link to the latest order/judgment PDF (when available).
- Store each search query locally in SQLite (DB excluded from repo for privacy).
- User-friendly error messages when no case is found or format changes.

Demo Note
For the demonstration video, a **sample case input** is used:
- **Case Type:** `CCH`
- **Case Number:** `1`
- **Filing Year:** `2023`

This input does not correspond to a real active case and will trigger the
**"Case not found or data format has changed"** message.  
This is intentional to demonstrate:
- The UI and form submission
- Data fetching from the court site
- Error handling for missing or invalid results

If a valid case number is entered, the app will display full case details
and a PDF link if available.

Legal & Privacy
- All data is sourced from the **public** eCourts portal.
- No private or sealed case information is accessed.
- The SQLite database is stored locally only and is excluded from the repository via `.gitignore`.

Setup
1. Install Python 3.9+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
