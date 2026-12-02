"""
10_build_fact_cancellations.py
Runs sql/07_fact_cancellations.sql to build fact_cancellations, then checks it against silver.

Stops before building if dim_customer does not yet have its -2 row (etl/09 must run first).
Checks: row count, customer keys (-1 and -2 counts, distinct IDs, pounds), DECIMAL types,
and a line-by-line match with silver (price exact, line_amount within 1e-6).

Run from the project folder: python etl/10_build_fact_cancellations.py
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
SQL_PATH = PROJECT_DIR / "sql" / "07_fact_cancellations.sql"

# Largest allowed difference between DECIMAL and silver line_amount. Issue 003 lines 277-279
# (per-row check; expected below 1e-6).
LINE_AMOUNT_TOLERANCE = 1e-6

# --- Expected values (targets only) ---
# Product cancellation lines: 17,914. Issue 003 lines 153, 183, 375.
EXPECTED_FACT_CANCEL_ROWS = 17914
# Lines with no customer ID (-1): 328. Issue 003 lines 20, 213, 369.
EXPECTED_NULL_ID_LINES = 328
# Lines whose customer ID is not in dim_customer (-2): 87. Issue 003 lines 21, 213, 369.
EXPECTED_NOT_IN_DIM_LINES = 87
# Distinct customer IDs on those 87 lines: 23. Issue 003 lines 21-22, 213.
EXPECTED_NOT_IN_DIM_IDS = 23
# The 328 + 87 lines together: £7,878.67 (absolute value). Issue 003 lines 219, 248, 369.
EXPECTED_COMBINED_LINES = 415
EXPECTED_COMBINED_AMOUNT = "7878.67"

con = duckdb.connect(str(DB_PATH))
try:
    # Stop if the -2 row is missing: without it the 87 lines would have no dim row to match.
    minus2_rows = con.execute("SELECT COUNT(*) FROM dim_customer WHERE customer_key = -2").fetchone()[0]
    assert minus2_rows == 1, (
        f"dim_customer has {minus2_rows} -2 rows; run etl/09_add_dim_customer_minus2.py first."
    )
    print("Pre-check: dim_customer has exactly one -2 row.\n")

    # Build the table from the SQL file.
    con.execute(SQL_PATH.read_text(encoding="utf-8"))
    print("Built fact_cancellations\n")

    # Row count.
    row_count = con.execute("SELECT COUNT(*) FROM fact_cancellations").fetchone()[0]
    print(f"Rows: {row_count:,}   expected {EXPECTED_FACT_CANCEL_ROWS:,}")
    assert row_count == EXPECTED_FACT_CANCEL_ROWS, "fact_cancellations row count differs from 17,914"

    # Customer keys: counts, distinct IDs, and pounds for the 415 lines.
    null_id_lines = con.execute("SELECT COUNT(*) FROM fact_cancellations WHERE customer_key = -1").fetchone()[0]
    not_in_dim_lines, not_in_dim_ids = con.execute("""
        SELECT COUNT(*), COUNT(DISTINCT customer_id)
        FROM fact_cancellations WHERE customer_key = -2
    """).fetchone()
    combined_lines, combined_amount = con.execute("""
        SELECT COUNT(*), CAST(SUM(ABS(line_amount)) AS DECIMAL(18, 2))
        FROM fact_cancellations WHERE customer_key IN (-1, -2)
    """).fetchone()
    print(f"Customer_key -1 (no ID): {null_id_lines:,}   expected {EXPECTED_NULL_ID_LINES}")
    print(f"Customer_key -2 (ID not in dim): {not_in_dim_lines:,}   expected {EXPECTED_NOT_IN_DIM_LINES}")
    print(f"Distinct IDs on -2 lines (count only): {not_in_dim_ids:,}   expected {EXPECTED_NOT_IN_DIM_IDS}")
    print(f"Lines -1 and -2 together: {combined_lines:,}   expected {EXPECTED_COMBINED_LINES}")
    print(f"£ on those lines (|line_amount|): {combined_amount}   expected {EXPECTED_COMBINED_AMOUNT}")

    # Every row must have a key that exists in dim_customer (or be -1 / -2, which do).
    unmatched_keys = con.execute("""
        SELECT COUNT(*) FROM fact_cancellations f
        WHERE NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_key = f.customer_key)
    """).fetchone()[0]
    print(f"Fact rows whose customer_key is not in dim_customer: {unmatched_keys:,}   expected 0")

    # Money types.
    money_types = con.execute("""
        SELECT column_name, data_type FROM information_schema.columns
        WHERE table_name = 'fact_cancellations' AND column_name IN ('price', 'line_amount')
        ORDER BY column_name
    """).fetchall()
    print("Money column types:")
    for column_name, data_type in money_types:
        print(f"  {column_name}: {data_type}")
    assert len(money_types) == 2, "fact_cancellations should have price and line_amount"
    for column_name, data_type in money_types:
        assert data_type.startswith("DECIMAL"), f"{column_name} is {data_type}, not DECIMAL"

    # Line-by-line check against silver. The ID is rebuilt with the same ORDER BY as sql/07.
    line_check = con.execute("""
        WITH silver_numbered AS (
            SELECT
                ROW_NUMBER() OVER (
                    ORDER BY invoice, stock_code_raw, description, quantity,
                             invoice_ts, price, customer_id, country
                ) AS cancellation_line_id,
                price AS silver_price,
                line_amount AS silver_line_amount
            FROM silver_transactions
            WHERE invoice_type = 'cancellation' AND is_product_code
        )
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE CAST(f.price AS DOUBLE) <> s.silver_price),
            MAX(ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount)),
            COUNT(*) FILTER (
                WHERE ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount) >= {tolerance}
            )
        FROM fact_cancellations f
        JOIN silver_numbered s ON s.cancellation_line_id = f.cancellation_line_id
    """.replace("{tolerance}", str(LINE_AMOUNT_TOLERANCE))).fetchone()
    matched_rows, price_not_exact, max_amount_diff, amount_over_tolerance = line_check

    print(f"\nFact rows matched to silver by line ID: {matched_rows:,}   (must equal {row_count:,})")
    print(f"Prices not exact vs silver: {price_not_exact:,}   (expected 0)")
    print(f"Max |DECIMAL line_amount - silver line_amount|: {max_amount_diff:.3e}")
    print(f"Rows with difference >= {LINE_AMOUNT_TOLERANCE:g}: {amount_over_tolerance:,}   (expected 0)")

    # Hard stops.
    assert matched_rows == row_count, "Some fact rows did not match a silver row."
    assert price_not_exact == 0, "Some DECIMAL prices differ from silver."
    assert amount_over_tolerance == 0, "Some line_amount differences exceed the tolerance."
    assert null_id_lines == EXPECTED_NULL_ID_LINES, "-1 line count differs from 328."
    assert not_in_dim_lines == EXPECTED_NOT_IN_DIM_LINES, "-2 line count differs from 87."
    assert not_in_dim_ids == EXPECTED_NOT_IN_DIM_IDS, "-2 distinct ID count differs from 23."
    assert combined_lines == EXPECTED_COMBINED_LINES, "Combined line count differs from 415."
    assert str(combined_amount) == EXPECTED_COMBINED_AMOUNT, "Combined £ differs from 7,878.67."
    assert unmatched_keys == 0, "Some fact rows have a customer_key missing from dim_customer."
    print("\nAll fact_cancellations build checks passed.")
finally:
    # Runs whether the checks passed or an assert failed.
    con.close()
