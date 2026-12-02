"""
09_add_dim_customer_minus2.py
Appends the one -2 row (customer with cancellations only; ID not in dim_customer) to dim_customer
(issue 003, Decision 2), using sql/06_dim_customer_add_cancellations_only.sql.

Proves four things, and stops if any fails:
  1. Before and after, the original rows (every row except key -2) have the same
     row hash, so the 5,853 original rows are unchanged.
  2. After the run there is exactly one -2 row.
  3. The row count is the same as before, plus one if the -2 row was missing.
  4. The -2 row is added only when it is missing (sql/06 checks first), so a repeat run adds
     no second row. This script checks the state after its own run. The repeat run itself is
     a separate step and is not done by this script.

Re-run this script after ANY rerun of etl/04 (sql/02 replaces dim_customer and drops the -2 row).
Run from the project folder: python etl/09_add_dim_customer_minus2.py
"""
import sys
import os
from pathlib import Path

import duckdb

# Print £ and other non-ASCII text correctly on Windows consoles.
sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent.parent
# Database path. Default: the project database. REVENUE_DB_PATH (optional) points at a
# copy, for rebuild tests only. Leave it unset for the real run.
DB_PATH = Path(os.environ.get("REVENUE_DB_PATH", str(PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb")))
SQL_PATH = PROJECT_DIR / "sql" / "06_dim_customer_add_cancellations_only.sql"

# --- Expected values (targets only) ---
# Original dim_customer rows before the -2 row. Issue 003 lines 120 (5,853 before this
# issue) and 357 (acceptance).
EXPECTED_ORIGINAL_ROWS = 5853
# Rows after the -2 row is present. Issue 003 lines 22 (Decision 2) and 357-358 (acceptance).
EXPECTED_ROWS_AFTER = 5854
# Exactly one -2 row at all times. Issue 003 line 360 (acceptance).
EXPECTED_MINUS2_ROWS = 1


def snapshot(connection):
    """Return (total rows, -2 rows, hash of every row except key -2).

    The hash is an MD5 over each row, cast to text, in key order. If any original
    row changes, the hash changes. The -2 row is left out so the same function
    gives comparable hashes before and after the insert.
    """
    total_rows = connection.execute("SELECT COUNT(*) FROM dim_customer").fetchone()[0]
    minus2_rows = connection.execute(
        "SELECT COUNT(*) FROM dim_customer WHERE customer_key = -2"
    ).fetchone()[0]
    original_rows_hash = connection.execute("""
        SELECT md5(string_agg(CAST(d AS VARCHAR), '|' ORDER BY d.customer_key))
        FROM dim_customer AS d
        WHERE d.customer_key <> -2
    """).fetchone()[0]
    return total_rows, minus2_rows, original_rows_hash


con = duckdb.connect(str(DB_PATH))
try:
    # Snapshot before the insert.
    rows_before, minus2_before, hash_before = snapshot(con)
    print(f"Before: rows {rows_before:,}; -2 rows {minus2_before}; original-row hash {hash_before}")

    # Stop early if the table has an unexpected size, so the insert never runs on a bad table.
    assert rows_before in (EXPECTED_ORIGINAL_ROWS, EXPECTED_ROWS_AFTER), (
        f"dim_customer has {rows_before:,} rows; expected {EXPECTED_ORIGINAL_ROWS:,} "
        f"(or {EXPECTED_ROWS_AFTER:,} if the -2 row is already there)."
    )

    # Run the insert. sql/06 adds the row only if it is missing.
    con.execute(SQL_PATH.read_text(encoding="utf-8"))

    # Snapshot after the insert.
    rows_after, minus2_after, hash_after = snapshot(con)
    print(f"After:  rows {rows_after:,}; -2 rows {minus2_after}; original-row hash {hash_after}")

    # The -2 row's own values, for the record (no customer data is in this row).
    minus2_values = con.execute("""
        SELECT customer_key, country, order_count, is_cohort_excluded, is_funnel_eligible, churn_status
        FROM dim_customer WHERE customer_key = -2
    """).fetchall()
    print(f"-2 row (should be one): {minus2_values}")
    # The -2 row must carry country = 'Unknown', the same as the -1 row (sql/02:86).
    assert minus2_values and minus2_values[0][1] == 'Unknown', "The -2 row country is not 'Unknown'."

    # Hard stops: the original rows did not change, and the table ends with exactly one -2 row.
    assert hash_after == hash_before, "The original rows changed during the insert."
    assert minus2_after == EXPECTED_MINUS2_ROWS, f"Expected one -2 row, found {minus2_after}."
    assert rows_after == EXPECTED_ROWS_AFTER, f"Expected {EXPECTED_ROWS_AFTER:,} rows, found {rows_after:,}."
    assert rows_after == rows_before + (1 if minus2_before == 0 else 0), "Row count moved unexpectedly."

    print("\nAll -2 row checks passed. Original rows unchanged; one -2 row.")
finally:
    # Runs whether the checks passed or an assert failed.
    con.close()
