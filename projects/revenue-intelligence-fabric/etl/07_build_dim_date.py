"""
07_build_dim_date.py
Runs sql/04_dim_date.sql against DuckDB, then checks dim_date:
row count, unique dates, no gaps, the date window, and the partial-month flag.
Expected values are cited to docs/issues/003-gold-tables.md.
Run from the project folder: python etl/07_build_dim_date.py
"""
import sys
from datetime import date
import os
from pathlib import Path

import duckdb

# Print £ and other non-ASCII text correctly on Windows consoles.
sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent.parent
# Database path. Default: the project database. REVENUE_DB_PATH (optional) points at a
# copy, for rebuild tests only. Leave it unset for the real run.
DB_PATH = Path(os.environ.get("REVENUE_DB_PATH", str(PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb")))
SQL_PATH = PROJECT_DIR / "sql" / "04_dim_date.sql"

# --- Expected values (targets only; every value below is computed) ---
# 739 days from 2009-12-01 to 2011-12-09 inclusive. Issue 003 lines 160 (expected 739),
# 267 (check 1) and 423 (assumption).
EXPECTED_DAYS = 739
# Window bounds. Issue 003 line 159 and data-quality-log.md:9.
EXPECTED_FIRST_DATE = date(2009, 12, 1)
EXPECTED_LAST_DATE = date(2011, 12, 9)
# Partial month: December 2011 is flagged. Derived, not in the issue doc: the data ends
# 2011-12-09, so Dec 1-9 = 9 days (metric-definitions.md section 4 names Dec 2011 as partial).
EXPECTED_PARTIAL_DAYS = 9

con = duckdb.connect(str(DB_PATH))
try:
    # Build the table from the SQL file (CREATE OR REPLACE, so a rerun is safe).
    con.execute(SQL_PATH.read_text(encoding="utf-8"))
    print("Built dim_date\n")

    def fetch_one(query):
        """Run a query that returns one row and give back that row."""
        return con.execute(query).fetchone()

    # Rows, distinct dates, and the first and last dates in the table.
    total_rows, distinct_dates, first_date, last_date = fetch_one("""
        SELECT COUNT(*), COUNT(DISTINCT date_key), MIN(date_key), MAX(date_key)
        FROM dim_date
    """)
    print(f"Rows:           {total_rows:,}   expected {EXPECTED_DAYS:,}")
    print(f"Distinct dates: {distinct_dates:,}   (must equal rows)")
    print(f"First date:     {first_date}   expected {EXPECTED_FIRST_DATE}")
    print(f"Last date:      {last_date}   expected {EXPECTED_LAST_DATE}")

    # No gaps: if the dates are continuous, the number of days from first to
    # last (inclusive) equals the row count. Empty table gives None; treat as failure.
    if first_date is None or last_date is None:
        raise AssertionError("dim_date is empty; the build produced no rows.")
    days_first_to_last = (last_date - first_date).days + 1
    print(f"Days first to last, inclusive: {days_first_to_last:,}   (must equal rows: gap-free)")

    # Partial-month flag: how many rows carry it, and which month it is.
    partial_rows = fetch_one("SELECT COUNT(*) FROM dim_date WHERE is_partial_month")[0]
    partial_months = con.execute("""
        SELECT month_start FROM dim_date WHERE is_partial_month GROUP BY month_start ORDER BY month_start
    """).fetchall()
    print(f"Rows flagged is_partial_month: {partial_rows:,}   expected {EXPECTED_PARTIAL_DAYS}")
    print(f"Partial month(s): {[row[0] for row in partial_months]}")

    # Hard stops. Any failure stops the build so no later step uses a bad calendar.
    assert total_rows == EXPECTED_DAYS, f"dim_date rows {total_rows} != {EXPECTED_DAYS}"
    assert distinct_dates == total_rows, "dim_date has duplicate dates"
    assert days_first_to_last == total_rows, "dim_date has gaps in its dates"
    assert first_date == EXPECTED_FIRST_DATE and last_date == EXPECTED_LAST_DATE, "window differs"
    assert partial_rows == EXPECTED_PARTIAL_DAYS, "partial-month row count differs"
    print("\nAll dim_date checks passed.")
finally:
    # Runs whether the checks passed or an assert failed.
    con.close()
