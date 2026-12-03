"""
01_clean.py
-----------
Builds the stable input file for the Kaplan-Meier (KM) survival step.

Reads:  data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv   (read-only)
Writes: data/processed/telco_clean.csv

What the output contains (one row per customer, 7,043 rows):
    customerID   text, unique per row (kept for traceability)
    tenure       whole number of months as a customer (time for KM)
    Churn        "Yes" or "No", spelled as in the raw file
    churn_event  1 if Churn == "Yes" (event observed), 0 if "No" (right-censored)
    Contract     "Month-to-month", "One year", "Two year"
    InternetService  "DSL", "Fiber optic", "No"

Why only these columns:
    The KM analysis needs time, event, and the two grouping factors. Other
    columns are not used, so they are left out here. TotalCharges is left
    out because it has 11 blank entries (see DATA_NOTES.md), and nothing in
    the KM analysis needs it.

Run from any folder:
    python demos/telco-churn/scripts/01_clean.py
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Paths: built from this script's location so the script runs from any folder
# ---------------------------------------------------------------------------

# The project folder is the parent of "scripts/"
PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_DIR / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
OUT_FILE = PROCESSED_DIR / "telco_clean.csv"

# Columns the KM step needs, plus customerID for traceability
KEEP_COLUMNS = [
    "customerID",
    "tenure",
    "Churn",
    "Contract",
    "InternetService",
]

# Exact category values seen in profiling. Any other value stops the script,
# so a changed file cannot slip through unnoticed.
ALLOWED_CHURN = {"Yes", "No"}
ALLOWED_CONTRACT = {"Month-to-month", "One year", "Two year"}
ALLOWED_INTERNET = {"DSL", "Fiber optic", "No"}

# Tenure in the profiled file runs from 0 to 72 months
TENURE_MIN = 0
TENURE_MAX = 72


def main() -> None:
    """Run the cleaning steps in order and print row counts after each one."""

    # Step 1: Read the raw file as text.
    # Why text: it stops pandas from changing values on the way in (for example
    # turning a blank TotalCharges into NaN without us seeing it). Types are set
    # explicitly in later steps.
    raw = pd.read_csv(RAW_FILE, dtype=str, keep_default_na=False)
    print(f"Step 1 - read raw file: {len(raw):,} rows, {raw.shape[1]} columns")

    # Step 2: Check the header has every column we need.
    # Why: a renamed column should fail loudly, not produce a wrong file.
    missing_columns = [c for c in KEEP_COLUMNS if c not in raw.columns]
    if missing_columns:
        raise SystemExit(f"Missing columns in raw file: {missing_columns}")
    print("Step 2 - required columns present")

    # Step 3: Keep only the needed columns. Row count does not change here.
    keep = raw[KEEP_COLUMNS].copy()
    print(f"Step 3 - keep {len(KEEP_COLUMNS)} columns: {len(keep):,} rows")

    # Step 4: Convert tenure to a whole number.
    # Why: KM needs numeric time. A value that is not a whole number stops the script.
    tenure_numeric = pd.to_numeric(keep["tenure"].str.strip(), errors="coerce")
    bad_tenure = tenure_numeric.isna() | (tenure_numeric % 1 != 0)
    if bad_tenure.any():
        raise SystemExit(f"{int(bad_tenure.sum())} tenure values are not whole numbers")
    keep["tenure"] = tenure_numeric.astype("int64")
    out_of_range = (keep["tenure"] < TENURE_MIN) | (keep["tenure"] > TENURE_MAX)
    if out_of_range.any():
        raise SystemExit(f"{int(out_of_range.sum())} tenure values outside {TENURE_MIN}-{TENURE_MAX}")
    print(f"Step 4 - tenure converted to whole numbers: {len(keep):,} rows")

    # Step 5: Check category spellings and create the event flag.
    # Why: exact spellings matter for filtering. churn_event = 1 marks a
    # an observed churn; 0 marks a current customer (right-censored at tenure).
    for column, allowed in [
        ("Churn", ALLOWED_CHURN),
        ("Contract", ALLOWED_CONTRACT),
        ("InternetService", ALLOWED_INTERNET),
    ]:
        unexpected = set(keep[column].unique()) - allowed
        if unexpected:
            raise SystemExit(f"Unexpected values in {column}: {sorted(unexpected)}")
    keep["churn_event"] = (keep["Churn"] == "Yes").astype("int64")
    print(f"Step 5 - categories checked, churn_event added: {len(keep):,} rows")

    # Step 6: Check customerID is unique.
    # Why: a duplicate ID would double-count a customer in the KM risk sets.
    duplicate_ids = int(keep["customerID"].duplicated().sum())
    if duplicate_ids:
        raise SystemExit(f"{duplicate_ids} duplicate customerID values")
    print(f"Step 6 - customerID unique: {len(keep):,} rows")

    # Step 7: Drop rows only if a rule says so. Here none apply, so the count is
    # unchanged. Rows with tenure 0 are kept: they are real customers with no
    # months observed yet. They have Churn == "No" (censored at 0) and do not
    # change the KM curve. Any drop must be counted and explained here.
    rows_before_drop = len(keep)
    keep = keep.dropna(subset=["tenure", "Churn"])
    print(f"Step 7 - drop rows with missing tenure or Churn: "
          f"{rows_before_drop - len(keep)} dropped, {len(keep):,} rows left")

    # Step 8: Write the processed file. The folder is created if it does not exist.
    # Raw data is never written to.
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    keep.to_csv(OUT_FILE, index=False)
    print(f"Step 8 - wrote {len(keep):,} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()
