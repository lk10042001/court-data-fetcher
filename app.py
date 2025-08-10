import streamlit as st
import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
import os

# Ensure DB folder exists
os.makedirs("db", exist_ok=True)
DB_PATH = "db/queries.db"

# SQLite setup
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_type TEXT,
    case_number TEXT,
    filing_year TEXT,
    raw_html TEXT,
    timestamp DATETIME
)
""")
conn.commit()

# Function to fetch case HTML from eCourts Faridabad portal
def fetch_case_data(case_type, case_number, filing_year):
    url = "https://services.ecourts.gov.in/ecourtindia_v6/?p=casestatus/casestatusindex"
    payload = {
        "state_code": "HR",    # Haryana
        "dist_code": "HR018",  # Faridabad
        "court_code": "1",     # Example court number
        "case_type": case_type,
        "case_no": case_number,
        "case_year": filing_year
    }
    r = requests.post(url, data=payload, timeout=15)
    r.raise_for_status()
    return r.text

# Function to parse case details from eCourts HTML
def parse_case_data(html):
    soup = BeautifulSoup(html, "html.parser")
    data = {
        "Petitioner": None,
        "Respondent": None,
        "Filing Date": None,
        "Next Hearing Date": None,
        "Latest Order Link": None
    }
    table = soup.find("table")
    if not table:
        return None
    for row in table.find_all("tr"):
        cells = [c.get_text(strip=True) for c in row.find_all("td")]
        if len(cells) >= 2:
            if "Petitioner" in cells[0]:
                data["Petitioner"] = cells[1]
            elif "Respondent" in cells[0]:
                data["Respondent"] = cells[1]
            elif "Filing Date" in cells[0]:
                data["Filing Date"] = cells[1]
            elif "Next Hearing Date" in cells[0]:
                data["Next Hearing Date"] = cells[1]
            elif "Order" in cells[0]:
                link = row.find("a")
                if link and link.get("href"):
                    data["Latest Order Link"] = link["href"]
    return data

# Streamlit UI
st.title("Faridabad District Court Case Data Fetcher")
st.caption("Data sourced from the eCourts Faridabad public portal")

case_type = st.selectbox(
    "Case Type",
    ["CCH", "CS", "CR", "EA"]  # Example case codes from eCourts
)
case_number = st.text_input("Case Number")
filing_year = st.number_input(
    "Filing Year",
    min_value=2000,
    max_value=datetime.now().year,
    step=1
)

if st.button("Fetch Case Data"):
    if not case_number:
        st.error("Please enter a case number.")
    else:
        try:
            html = fetch_case_data(case_type, case_number, filing_year)
            # Save query locally
            c.execute(
                "INSERT INTO queries (case_type, case_number, filing_year, raw_html, timestamp) VALUES (?, ?, ?, ?, ?)",
                (case_type, case_number, str(filing_year), html, datetime.now())
            )
            conn.commit()

            parsed = parse_case_data(html)
            if parsed:
                st.subheader("Case Details")
                st.write(f"**Petitioner:** {parsed['Petitioner']}")
                st.write(f"**Respondent:** {parsed['Respondent']}")
                st.write(f"**Filing Date:** {parsed['Filing Date']}")
                st.write(f"**Next Hearing Date:** {parsed['Next Hearing Date']}")
                if parsed["Latest Order Link"]:
                    st.markdown(f"[Download Latest Order]({parsed['Latest Order Link']})")
            else:
                st.warning("Case not found or data format has changed.")
        except Exception as e:
            st.error(f"Error fetching data: {e}")



