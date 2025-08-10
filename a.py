# ------------- Final CAP Round-1 Extractor ----------------
# Requirements: pip install pdfplumber pandas

import re
import pdfplumber
import pandas as pd

# Input & Output
PDF_PATH = "2024ENGG_CAP1_CutOff_removed.pdf"
OUT_CSV = "final_cap_round1_cutoffs.csv"

# --- Regex patterns ---
re_college = re.compile(r"^(\d{5})\s*[-–]\s*(.+)")
re_branch = re.compile(r"^(\d{10})\s*[-–]\s*(.+)")
re_status = re.compile(r"^Status\s*:\s*(.+)", re.I)
re_level = re.compile(r"^(State Level|Home University Seats.*|Other Than Home University Seats.*)", re.I)
re_percentiles = re.compile(r"\(([\d\.]+)\)")
re_valid_category = re.compile(r"^(?!STAGE$)(?!I$)(?!II$)(?!CAP$)([A-Z]{2,}[A-Z0-9]*S?)$")

# Context variables
curr_college_id = None
curr_college_name = None
curr_home_univ = None
curr_branch_code = None
curr_branch_name = None
curr_seat_level = None
last_categories = []
records = []

# --- PDF Processing ---
with pdfplumber.open(PDF_PATH) as pdf:
    for pnum, page in enumerate(pdf.pages, start=1):
        text = page.extract_text()
        if not text:
            continue

        lines = text.splitlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # (1) College line
            m = re_college.match(line)
            if m:
                curr_college_id, curr_college_name = m.groups()
                continue

            # (2) Home university / status
            m = re_status.match(line)
            if m:
                curr_home_univ = m.group(1).strip()
                continue

            # (3) Branch line
            m = re_branch.match(line)
            if m:
                curr_branch_code, curr_branch_name = m.groups()
                continue

            # (4) Seat Level
            m = re_level.match(line)
            if m:
                curr_seat_level = m.group(1).strip()
                continue

            # (5) Detect categories line
            tokens = re.sub(r"\s{2,}", " ", line).split()
            valid_cats = [t for t in tokens if re_valid_category.match(t)]
            if valid_cats and not all(t.isdigit() for t in valid_cats):
                last_categories = valid_cats
                continue

            # (6) Detect percentile line
            percentiles = re.findall(re_percentiles, line)
            if percentiles and last_categories:
                count = min(len(last_categories), len(percentiles))
                for i in range(count):
                    records.append({
                        "College_Id": curr_college_id,
                        "College_Name": curr_college_name,
                        "Branch_Id": curr_branch_code,
                        "Branch_Name": curr_branch_name,
                        "Seat_Level": curr_seat_level,
                        "Category": last_categories[i],
                        "Percentile": percentiles[i]
                    })
                last_categories = []  # Reset

# --- Save to CSV ---
df = pd.DataFrame(records)
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
print(f"✅ Extracted {len(df)} rows to '{OUT_CSV}'")

