"""
08_build_fact_sales.py
Step 1: prove that a DECIMAL scale loses no digits against silver (issue 003, Decision 6,
line 48; the proof method and thresholds are data-intake's, see the comments below).
Step 2: run sql/05_fact_sales.sql to build fact_sales.
Step 3: check the new table against silver, line by line.

The proof runs first. If the smallest lossless scale is not the scale written in
sql/05 (DECIMAL(18,3)), the script stops before building anything.

Run from the project folder: python etl/08_build_fact_sales.py
"""
import sys
from decimal import Decimal
import os
from pathlib import Path

import duckdb

# Print £ and other non-ASCII text correctly on Windows consoles.
sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent.parent
# Database path. Default: the project database. REVENUE_DB_PATH (optional) points at a
# copy, for rebuild tests only. Leave it unset for the real run.
DB_PATH = Path(os.environ.get("REVENUE_DB_PATH", str(PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb")))
SQL_PATH = PROJECT_DIR / "sql" / "05_fact_sales.sql"

# --- Constants that must agree with sql/05 ---
# Scale written into sql/05 (DECIMAL(18,3)). Chosen from the proof below. Decision 6
# (issue 003 line 48) asks for an exact DECIMAL scale; the scale itself is data-intake's choice.
SCALE_IN_SQL = 3
# Precision written into sql/05.
PRECISION_IN_SQL = 18
# A price counts as exact at scale s if it is within this distance of ROUND(price, s).
# data-intake implementation choice (not in the issue doc).
PRICE_EXACT_TOLERANCE = 1e-9
# Largest scale tried in the proof: 6. data-intake implementation choice (the coordinator's
# build instruction); the issue doc sets no maximum.
MAX_SCALE_TRIED = 6
# Largest allowed difference between DECIMAL line_amount and silver's DOUBLE line_amount.
# Issue 003 lines 277-279 (per-row check; expected below 1e-6).
LINE_AMOUNT_TOLERANCE = 1e-6

# --- Expected values (targets only) ---
# Valid sale lines: 1,003,343. Issue 003 line 182 (silver-reconciliation.md:93) and line 375.
EXPECTED_FACT_SALES_ROWS = 1003343

con = duckdb.connect(str(DB_PATH))
try:
    # ---------------------------------------------------------------
    # Step 1: lossless-scale proof (read-only queries on silver).
    # ---------------------------------------------------------------
    print("Step 1: lossless-scale proof (issue 003 lines 259-264)\n")
    print(f"{'Scale s':>8}{'Silver prices not exact at s (all rows)':>44}"
          f"{'Fact-line prices not exact at s':>38}")

    # For each candidate scale, count prices that differ from their rounded value.
    # Two counts: all silver rows (the test the decision names), and fact lines only.
    scale_results = []
    for candidate_scale in range(0, MAX_SCALE_TRIED + 1):
        failing_all = con.execute(f"""
            SELECT COUNT(*) FROM silver_transactions
            WHERE ABS(price - ROUND(price, {candidate_scale})) >= {PRICE_EXACT_TOLERANCE}
        """).fetchone()[0]
        failing_fact_lines = con.execute(f"""
            SELECT COUNT(*) FROM silver_transactions
            WHERE (is_valid_sale_line OR (invoice_type = 'cancellation' AND is_product_code))
              AND ABS(price - ROUND(price, {candidate_scale})) >= {PRICE_EXACT_TOLERANCE}
        """).fetchone()[0]
        scale_results.append((candidate_scale, failing_all, failing_fact_lines))
        print(f"{candidate_scale:>8}{failing_all:>44,}{failing_fact_lines:>38,}")

    # The smallest scale with zero failures over all silver rows.
    lossless_scales = [scale for scale, failing_all, _ in scale_results if failing_all == 0]
    if not lossless_scales:
        raise AssertionError(
            f"No scale up to {MAX_SCALE_TRIED} is lossless. Stop and ask Shay (issue 003 lines 263-264)."
        )
    smallest_lossless_scale = lossless_scales[0]
    print(f"\nSmallest lossless scale over all silver prices: {smallest_lossless_scale}")
    print(f"Scale written in sql/05: {SCALE_IN_SQL}")

    # Precision: integer digits of the largest |line_amount| over the fact lines, plus the scale.
    max_abs_line_amount = con.execute("""
        SELECT MAX(ABS(quantity * price))
        FROM silver_transactions
        WHERE is_valid_sale_line
           OR (invoice_type = 'cancellation' AND is_product_code)
    """).fetchone()[0]
    integer_digits_needed = len(str(int(max_abs_line_amount)))
    digits_needed = integer_digits_needed + SCALE_IN_SQL
    print(f"Largest |line_amount| on fact lines (silver DOUBLE): {max_abs_line_amount:,.1f}")
    print(f"Digits needed: {digits_needed}; precision written in sql/05: {PRECISION_IN_SQL}")

    # Hard stops before anything is built.
    assert smallest_lossless_scale == SCALE_IN_SQL, (
        f"Lossless scale is {smallest_lossless_scale}, but sql/05 uses {SCALE_IN_SQL}. "
        "Fix sql/05 and this script together, after review."
    )
    assert digits_needed <= PRECISION_IN_SQL, "Precision too small for the largest line_amount."
    print("Proof passed: the chosen scale and precision lose no digits.\n")

    # ---------------------------------------------------------------
    # Step 2: build fact_sales from the SQL file.
    # ---------------------------------------------------------------
    con.execute(SQL_PATH.read_text(encoding="utf-8"))
    print("Step 2: built fact_sales\n")

    row_count = con.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
    print(f"Rows: {row_count:,}   expected {EXPECTED_FACT_SALES_ROWS:,} (issue 003 line 182)")
    assert row_count == EXPECTED_FACT_SALES_ROWS, "fact_sales row count differs from 1,003,343"

    # Column types: price and line_amount must be DECIMAL, not DOUBLE.
    money_types = con.execute("""
        SELECT column_name, data_type FROM information_schema.columns
        WHERE table_name = 'fact_sales' AND column_name IN ('price', 'line_amount')
        ORDER BY column_name
    """).fetchall()
    print("Money column types:")
    for column_name, data_type in money_types:
        print(f"  {column_name}: {data_type}")
    if len(money_types) != 2:
        raise AssertionError("fact_sales should have exactly price and line_amount as money columns")
    for column_name, data_type in money_types:
        assert data_type.startswith("DECIMAL"), f"{column_name} is {data_type}, not DECIMAL"

    # ---------------------------------------------------------------
    # Step 3: line-by-line check against silver.
    # sales_line_id is rebuilt here with the same ORDER BY as sql/05, so each fact row
    # lines up with its silver row. The ORDER BY must match sql/05 exactly.
    # ---------------------------------------------------------------
    print("\nStep 3: line-by-line check against silver\n")
    line_check = con.execute("""
        WITH silver_numbered AS (
            SELECT
                ROW_NUMBER() OVER (
                    ORDER BY invoice, stock_code_raw, description, quantity,
                             invoice_ts, price, customer_id, country
                ) AS sales_line_id,
                price AS silver_price,
                line_amount AS silver_line_amount
            FROM silver_transactions
            WHERE is_valid_sale_line
        )
        SELECT
            COUNT(*)                                                       AS matched_rows,
            COUNT(*) FILTER (WHERE CAST(f.price AS DOUBLE) <> s.silver_price) AS price_not_exact,
            MAX(ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount))  AS max_line_amount_diff,
            COUNT(*) FILTER (
                WHERE ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount)
                      >= {tolerance}
            )                                                              AS line_amount_over_tolerance
        FROM fact_sales f
        JOIN silver_numbered s ON s.sales_line_id = f.sales_line_id
    """.replace("{tolerance}", str(LINE_AMOUNT_TOLERANCE))).fetchone()
    matched_rows, price_not_exact, max_line_amount_diff, line_amount_over_tolerance = line_check

    print(f"Fact rows matched to silver by line ID: {matched_rows:,}   (must equal {row_count:,})")
    print(f"Prices not exact (DECIMAL cast to DOUBLE vs silver): {price_not_exact:,}   (expected 0)")
    print(f"Max |DECIMAL line_amount - silver line_amount|: {max_line_amount_diff:.3e}")
    print(f"Rows with difference >= {LINE_AMOUNT_TOLERANCE:g}: {line_amount_over_tolerance:,}   (expected 0)")

    # Hard stops: every fact row must match silver exactly on price and within tolerance on amount.
    assert matched_rows == row_count, "Some fact rows did not match a silver row."
    assert price_not_exact == 0, "Some DECIMAL prices differ from silver: scale is not lossless."
    assert line_amount_over_tolerance == 0, "Some line_amount differences exceed the tolerance."
    print("\nAll fact_sales build checks passed.")
finally:
    # Runs whether the checks passed or an assert failed.
    con.close()
