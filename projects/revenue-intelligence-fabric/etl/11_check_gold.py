"""
11_check_gold.py
All gold-table checks for Issue 003. Read-only: the database is opened with read_only=True.

Writes data/processed/results/gold_checks.csv, one row per check, and stops (exit 1)
if any check FAILs. The CSV is written first, so a FAIL is always on record.

RULE: every VALUE in this script is computed from the database. The only typed-in numbers
are the EXPECTED targets, and each one cites its line in docs/issues/003-gold-tables.md.

Money: gold money is exact DECIMAL (issue 003, Decision 6). Gold totals are rounded to the
penny only for comparison, and must equal the targets exactly (difference 0.00).
Silver is DOUBLE, so its live comparison is penny-rounded and reported as secondary.

Privacy: no customer IDs are printed or saved (only counts and pounds). Product codes are
printed only in the non-product C-line breakdown (codes and pounds, no descriptions).

Run from the project folder: python etl/11_check_gold.py
"""
import sys
from decimal import Decimal
import os
from pathlib import Path

import duckdb
import pandas as pd

# Print £ and other non-ASCII text correctly on Windows consoles.
sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent.parent
# Database path. Default: the project database. REVENUE_DB_PATH (optional) points at a
# copy, for rebuild tests only. Leave it unset for the real run.
DB_PATH = Path(os.environ.get("REVENUE_DB_PATH", str(PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb")))
RESULTS_DIR = PROJECT_DIR / "data" / "processed" / "results"
OUTPUT_PATH = RESULTS_DIR / "gold_checks.csv"

# Tolerance for DECIMAL line_amount against silver's DOUBLE: issue 003 lines 277-279
# (per-row check, expected below 1e-6).
LINE_AMOUNT_TOLERANCE = 1e-6
# The scale written in sql/05 and sql/07 (chosen by the etl/08 proof; issue 003 lines 48,
# 259-264). Checked again below.
SCALE_IN_SQL = 3

# --- Expected values (targets only; never used to compute a value) ---
# Line counts. Issue 003 lines 182 (valid sale), 183 (product C), 200 (all C), 375
# (acceptance).
EXPECTED_VALID_SALE_LINES = 1003343
EXPECTED_PRODUCT_CANCEL_LINES = 17914
EXPECTED_ALL_C_LINES = 19104
# Non-product C lines and pounds. Issue 003 lines 16 (Decision 1), 200-201, 395.
EXPECTED_NONPRODUCT_C_LINES = 1190
EXPECTED_NONPRODUCT_C_AMOUNT = Decimal("746371.78")
# Silver row bridge. Issue 003 lines 207-208, 397.
EXPECTED_EXCLUDED_SALE_LINES = 10583
EXPECTED_BAD_DEBT_LINES = 6
EXPECTED_SILVER_TOTAL_LINES = 1033036
# Revenue to the penny. Issue 003 lines 19 (cancelled, Decision 1), 48 (Decision 6), 166,
# 184-186 (table), 378-379 (acceptance).
EXPECTED_GROSS = Decimal("19644510.34")
EXPECTED_CANCELLED = Decimal("716425.97")
EXPECTED_NET = Decimal("18928084.37")
# Known customers (customer_key > 0). Issue 003 lines 187 (table), 284 (check 4a), 381.
EXPECTED_KNOWN_CUSTOMERS = 5852
# Order counts. Issue 003 lines 39 (note), 188-189 (table), 244-245 (analysis requirements),
# 40 and 246 (no-ID invoices).
EXPECTED_TOTAL_ORDERS = 39520
EXPECTED_KNOWN_CUSTOMER_ORDERS = 36598
EXPECTED_NO_ID_INVOICES = 2922
# SUM(dim_customer.order_count) over keys > 0. Issue 003 lines 41-42 (note), 282-283 (cross-check),
# 386-387 (acceptance).
EXPECTED_SUM_ORDER_COUNT_KNOWN = 36598
# dim_date: 739 days. Issue 003 lines 160 (expected 739), 267 (check 1), 423 (assumption).
EXPECTED_DIM_DATE_ROWS = 739
# Partial month rows (Dec 1-9 2011). Derived: the data ends 2011-12-09 (metric-definitions.md section 4).
EXPECTED_PARTIAL_DATE_ROWS = 9
# dim_customer: 5,854 rows after the -2 row. Issue 003 lines 22 (Decision 2), 271 (check 3),
# 357-358 (acceptance).
EXPECTED_DIM_CUSTOMER_ROWS = 5854
# dim_product: 4,739 rows. Issue 003 lines 122 (context), 241 (code bridge), 357 (acceptance).
EXPECTED_DIM_PRODUCT_ROWS = 4739
# Customer keys on fact_sales: 226,760 on -1. Issue 003 lines 211 (Decision 2 note) and 368
# (acceptance).
EXPECTED_SALES_NULL_ID_LINES = 226760
# Customer keys on fact_cancellations. Issue 003 lines 20, 213 (328 and 87 lines), 219
# (415 lines and £7,878.67), 369 (acceptance).
EXPECTED_CANCEL_NULL_ID_LINES = 328
EXPECTED_CANCEL_NOT_IN_DIM_LINES = 87
EXPECTED_CANCEL_NOT_IN_DIM_IDS = 23
EXPECTED_COMBINED_CANCEL_AMOUNT = Decimal("7878.67")
EXPECTED_COMBINED_CANCEL_LINES = 415
# Customer-filter check. Issue 003 lines 284-286 (check 4a; the -2 row is the one extra key).
EXPECTED_NOT_MINUS1_MINUS_GT0 = 1
# Dec 2009 cohort: 952 customers. Issue 003 lines 224, 288, 398; model-reconciliation.md:25.
EXPECTED_COHORT_CUSTOMERS = 952
# Option B. Issue 003 lines 238-241 (352 + 18 = 370 out of scope; 5,109 codes; 4,739 in scope)
# and 400-401 (acceptance).
EXPECTED_PRODUCT_CODES_IN_SILVER = 5109
EXPECTED_OUT_OF_SCOPE_NULL_DESC_CODES = 352
EXPECTED_OUT_OF_SCOPE_DESCRIBED_CODES = 18
EXPECTED_CODE_BRIDGE = 4739
# Lossless price proof: silver prices not exact at SCALE_IN_SQL. Issue 003 line 48 (Decision 6)
# and lines 259-264 (DECIMAL scale).
EXPECTED_PRICES_NOT_EXACT = 0
# Columns that must be DECIMAL in the two facts. Issue 003 line 48 (Decision 6); acceptance line 376.
EXPECTED_DECIMAL_COLUMNS = 4
# Dec 2011 partial month flag: rows flagged. See EXPECTED_PARTIAL_DATE_ROWS above.

# Results. One dict per check; written to CSV at the end.
results = []


def add_result(check_id, description, actual, expected, difference, status, note):
    """Store one check result. All cells are text, so the CSV shows exactly what is printed."""
    results.append({
        "check_id": check_id,
        "check": description,
        "actual": "" if actual is None else str(actual),
        "expected": "" if expected is None else str(expected),
        "difference": "" if difference is None else str(difference),
        "status": status,
        "note": note,
    })


def check_count(check_id, description, actual, expected, note=""):
    """Whole-number check: passes only when actual equals expected exactly.
    expected = None means report only (status INFO)."""
    actual = int(actual)
    if expected is None:
        add_result(check_id, description, actual, None, None, "INFO", note)
        return
    expected = int(expected)
    difference = actual - expected
    status = "PASS" if difference == 0 else "FAIL"
    add_result(check_id, description, actual, expected, difference, status, note)


def check_money(check_id, description, actual_decimal, expected_decimal, note=""):
    """Exact money check: the DECIMAL total is rounded to the penny, then compared
    with the target. Difference is exact DECIMAL (shown to 2 places)."""
    rounded_actual = Decimal(actual_decimal).quantize(Decimal("0.01"))
    difference = rounded_actual - expected_decimal
    status = "PASS" if difference == 0 else "FAIL"
    add_result(check_id, description, rounded_actual, expected_decimal,
               difference.quantize(Decimal("0.01")), status, note)


def info(check_id, description, actual, note=""):
    """Report-only row: no expected value, status INFO."""
    add_result(check_id, description, actual, None, None, "INFO", note)


def silver_numbered_sql(silver_filter):
    """SQL for silver's lines, numbered with the same 8-column ORDER BY as sql/05 and sql/07.
    Used to line up each fact row with its silver row. The ORDER BY must match sql/05 and sql/07."""
    return f"""
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY invoice, stock_code_raw, description, quantity,
                         invoice_ts, price, customer_id, country
            ) AS line_id,
            price AS silver_price,
            line_amount AS silver_line_amount
        FROM silver_transactions
        WHERE {silver_filter}
    """


con = duckdb.connect(str(DB_PATH), read_only=True)
try:
    def scalar(sql):
        """Run a query that returns one value and give it back (None if the query returns no row)."""
        row = con.execute(sql).fetchone()
        return None if row is None else row[0]

    # ==================================================================
    # Preliminary: the tables exist and the -2 row is there exactly once.
    # ==================================================================
    print("Preliminary: tables present\n")
    table_names = [row[0] for row in con.execute("SHOW TABLES").fetchall()]
    for needed in ["dim_date", "fact_sales", "fact_cancellations", "dim_customer", "dim_product",
                   "silver_transactions"]:
        assert needed in table_names, f"Table {needed} is missing. Run the build steps first."
    minus2_rows = scalar("""
        SELECT COUNT(*) FROM dim_customer
        WHERE customer_key = -2 AND country = 'Unknown'
    """)
    check_count("P1", "dim_customer -2 row: exactly one, with country = 'Unknown'",
                minus2_rows, 1, "etl/09 appends this row (Decision 2); country matches the -1 row")

    # ==================================================================
    # Check 1: grain. Line IDs unique; row count equals distinct 8-column silver tuples.
    # ==================================================================
    print("Check 1: grain\n")
    sales_rows = scalar("SELECT COUNT(*) FROM fact_sales")
    check_count("1a", "fact_sales rows", sales_rows, EXPECTED_VALID_SALE_LINES,
                "Valid sale lines, issue 003 lines 182, 375")
    sales_distinct_ids = scalar("SELECT COUNT(DISTINCT sales_line_id) FROM fact_sales")
    check_count("1b", "fact_sales distinct sales_line_id (must equal rows)",
                sales_distinct_ids, sales_rows, "Computed: equals row count")
    silver_sale_tuples = scalar("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT invoice, stock_code_raw, description, quantity,
                   invoice_ts, price, customer_id, country
            FROM silver_transactions WHERE is_valid_sale_line
        ) t
    """)
    check_count("1c", "Distinct 8-column silver tuples on valid sale lines (must equal fact_sales rows)",
                silver_sale_tuples, sales_rows, "Computed from silver")

    cancel_rows = scalar("SELECT COUNT(*) FROM fact_cancellations")
    check_count("1d", "fact_cancellations rows", cancel_rows, EXPECTED_PRODUCT_CANCEL_LINES,
                "Product C lines, issue 003 lines 183, 375")
    cancel_distinct_ids = scalar("SELECT COUNT(DISTINCT cancellation_line_id) FROM fact_cancellations")
    check_count("1e", "fact_cancellations distinct cancellation_line_id (must equal rows)",
                cancel_distinct_ids, cancel_rows, "Computed: equals row count")
    silver_cancel_tuples = scalar("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT invoice, stock_code_raw, description, quantity,
                   invoice_ts, price, customer_id, country
            FROM silver_transactions
            WHERE invoice_type = 'cancellation' AND is_product_code
        ) t
    """)
    check_count("1f", "Distinct 8-column silver tuples on product C lines (must equal fact rows)",
                silver_cancel_tuples, cancel_rows, "Computed from silver")

    date_rows = scalar("SELECT COUNT(*) FROM dim_date")
    check_count("1g", "dim_date rows", date_rows, EXPECTED_DIM_DATE_ROWS,
                "Issue 003 lines 160, 267")
    date_distinct = scalar("SELECT COUNT(DISTINCT date_key) FROM dim_date")
    check_count("1h", "dim_date distinct dates (must equal rows)", date_distinct, date_rows,
                "Computed: no duplicate dates")
    date_span = scalar("SELECT CAST(MAX(date_key) - MIN(date_key) AS INTEGER) + 1 FROM dim_date")
    check_count("1i", "dim_date days from first to last, inclusive (must equal rows: gap-free)",
                date_span, date_rows, "Computed: no gaps")
    partial_rows = scalar("SELECT COUNT(*) FROM dim_date WHERE is_partial_month")
    check_count("1j", "dim_date rows flagged is_partial_month", partial_rows,
                EXPECTED_PARTIAL_DATE_ROWS, "Dec 1-9 2011; metric-definitions.md section 4")

    # ==================================================================
    # Check 2: keys match. Unmatched keys are 0; customer keys per Decision 2.
    # ==================================================================
    print("Check 2: keys\n")
    unmatched_product_sales = scalar("""
        SELECT COUNT(*) FROM fact_sales f
        WHERE NOT EXISTS (SELECT 1 FROM dim_product p WHERE p.product_key = f.product_key)
    """)
    check_count("2a", "fact_sales product_key not in dim_product", unmatched_product_sales, 0,
                "Option (a), issue 003 lines 235-237")
    unmatched_product_cancel = scalar("""
        SELECT COUNT(*) FROM fact_cancellations f
        WHERE NOT EXISTS (SELECT 1 FROM dim_product p WHERE p.product_key = f.product_key)
    """)
    check_count("2b", "fact_cancellations product_key not in dim_product",
                unmatched_product_cancel, 0, "Option (a)")
    unmatched_date = scalar("""
        SELECT (SELECT COUNT(*) FROM fact_sales f
                WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key = f.date_key))
             + (SELECT COUNT(*) FROM fact_cancellations f
                WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key = f.date_key))
    """)
    check_count("2c", "Both facts: date_key not in dim_date (both facts)", unmatched_date, 0)

    sales_null_id = scalar("SELECT COUNT(*) FROM fact_sales WHERE customer_key = -1")
    check_count("2d", "fact_sales lines with customer_key = -1 (no customer ID)",
                sales_null_id, EXPECTED_SALES_NULL_ID_LINES,
                "Decision 2; issue 003 lines 211, 368")
    sales_null_pounds = scalar("SELECT CAST(COALESCE(SUM(line_amount), 0) AS DECIMAL(18, 2)) FROM fact_sales WHERE customer_key = -1")
    info("2e", "fact_sales £ on customer_key = -1 lines (signed sum of line_amount)",
         sales_null_pounds, "Reported with the count; no expected value in the issue doc")
    sales_unmatched_customers = scalar("""
        SELECT COUNT(*) FROM fact_sales f
        WHERE f.customer_key <> -1
          AND NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_key = f.customer_key)
    """)
    check_count("2f", "fact_sales customer_key not -1 and not in dim_customer",
                sales_unmatched_customers, 0, "Must be 0 (Decision 2)")

    cancel_null_id = scalar("SELECT COUNT(*) FROM fact_cancellations WHERE customer_key = -1")
    check_count("2g", "fact_cancellations lines with customer_key = -1 (no customer ID)",
                cancel_null_id, EXPECTED_CANCEL_NULL_ID_LINES, "Issue 003 lines 213, 369")
    cancel_not_in_dim_lines, cancel_not_in_dim_ids = con.execute("""
        SELECT COUNT(*), COUNT(DISTINCT customer_id)
        FROM fact_cancellations WHERE customer_key = -2
    """).fetchone()
    check_count("2h", "fact_cancellations lines with customer_key = -2 (ID not in dim_customer)",
                cancel_not_in_dim_lines, EXPECTED_CANCEL_NOT_IN_DIM_LINES, "Issue 003 lines 213, 369")
    check_count("2i", "Distinct customer IDs on the -2 lines (count only; IDs not shown)",
                cancel_not_in_dim_ids, EXPECTED_CANCEL_NOT_IN_DIM_IDS, "Issue 003 lines 21-22, 213")
    combined_cancel_lines, combined_cancel_amount = con.execute("""
        SELECT COUNT(*), CAST(SUM(ABS(line_amount)) AS DECIMAL(18, 2))
        FROM fact_cancellations WHERE customer_key IN (-1, -2)
    """).fetchone()
    check_count("2j", "fact_cancellations lines with key -1 or -2 (combined)",
                combined_cancel_lines, EXPECTED_COMBINED_CANCEL_LINES, "Issue 003 line 219")
    check_money("2k", "fact_cancellations £ on key -1 or -2 lines (|line_amount|, combined)",
                combined_cancel_amount, EXPECTED_COMBINED_CANCEL_AMOUNT, "Issue 003 lines 219, 248, 369")
    cancel_unmatched_customers = scalar("""
        SELECT COUNT(*) FROM fact_cancellations f
        WHERE f.customer_key NOT IN (-1, -2)
          AND NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_key = f.customer_key)
    """)
    check_count("2l", "fact_cancellations customer_key not -1/-2 and not in dim_customer",
                cancel_unmatched_customers, 0, "Must be 0")
    # Raw customer_id stays on both facts and agrees with the key (Decision 2).
    raw_id_mismatches = scalar("""
        SELECT
            (SELECT COUNT(*) FROM fact_sales
             WHERE (customer_key = -1 AND customer_id IS NOT NULL)
                OR (customer_key > 0 AND customer_id IS DISTINCT FROM customer_key))
          + (SELECT COUNT(*) FROM fact_cancellations
             WHERE (customer_key = -1 AND customer_id IS NOT NULL)
                OR (customer_key = -2 AND customer_id IS NULL)
                OR (customer_key > 0 AND customer_id IS DISTINCT FROM customer_key))
    """)
    check_count("2m", "Raw customer_id agrees with customer_key on both facts (mismatches)",
                raw_id_mismatches, 0, "Decision 2: raw customer_id kept on both facts")

    # ==================================================================
    # Check 3: joins add no rows; each dimension has distinct keys = rows.
    # ==================================================================
    print("Check 3: joins\n")
    sales_after_left_join = scalar("""
        SELECT COUNT(*) FROM fact_sales f
        LEFT JOIN dim_product p ON p.product_key = f.product_key
        LEFT JOIN dim_customer c ON c.customer_key = f.customer_key
        LEFT JOIN dim_date d ON d.date_key = f.date_key
    """)
    check_count("3a", "fact_sales rows after LEFT JOIN to all three dimensions (must equal rows before)",
                sales_after_left_join, sales_rows, "Computed")
    cancel_after_left_join = scalar("""
        SELECT COUNT(*) FROM fact_cancellations f
        LEFT JOIN dim_product p ON p.product_key = f.product_key
        LEFT JOIN dim_customer c ON c.customer_key = f.customer_key
        LEFT JOIN dim_date d ON d.date_key = f.date_key
    """)
    check_count("3b", "fact_cancellations rows after LEFT JOIN to all three dimensions",
                cancel_after_left_join, cancel_rows, "Computed")
    customer_rows = scalar("SELECT COUNT(*) FROM dim_customer")
    customer_distinct = scalar("SELECT COUNT(DISTINCT customer_key) FROM dim_customer")
    check_count("3c", "dim_customer rows", customer_rows, EXPECTED_DIM_CUSTOMER_ROWS,
                "Issue 003 lines 22, 271, 357-358")
    check_count("3d", "dim_customer distinct keys (must equal rows)", customer_distinct, customer_rows)
    product_rows = scalar("SELECT COUNT(*) FROM dim_product")
    product_distinct = scalar("SELECT COUNT(DISTINCT product_key) FROM dim_product")
    check_count("3e", "dim_product rows", product_rows, EXPECTED_DIM_PRODUCT_ROWS, "Issue 003 lines 122, 241")
    check_count("3f", "dim_product distinct keys (must equal rows)", product_distinct, product_rows)
    check_count("3g", "dim_date distinct keys (must equal rows)", date_distinct, date_rows)

    # ==================================================================
    # Check 4: reconciliation after INNER JOIN to all three dimensions.
    # ==================================================================
    print("Check 4: reconciliation\n")
    sales_inner_rows = scalar("""
        SELECT COUNT(*) FROM fact_sales f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
    """)
    check_count("4a", "Valid sale lines after INNER JOIN to all three dimensions",
                sales_inner_rows, EXPECTED_VALID_SALE_LINES, "Issue 003 lines 182, 375")
    cancel_inner_rows = scalar("""
        SELECT COUNT(*) FROM fact_cancellations f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
    """)
    check_count("4b", "Product cancellation lines after INNER JOIN to all three dimensions",
                cancel_inner_rows, EXPECTED_PRODUCT_CANCEL_LINES, "Issue 003 lines 183, 375")

    # Gross: DECIMAL sum of line_amount over valid sales, joined to all three dimensions.
    gross_unrounded = con.execute("""
        SELECT CAST(SUM(f.line_amount) AS DECIMAL(38, 3)) FROM fact_sales f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
    """).fetchone()[0]
    # Cancelled: DECIMAL sum of |line_amount| over product C lines (line_amount is negative).
    cancelled_unrounded = con.execute("""
        SELECT CAST(-SUM(f.line_amount) AS DECIMAL(38, 3)) FROM fact_cancellations f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
    """).fetchone()[0]
    positive_cancel_amounts = scalar("SELECT COUNT(*) FROM fact_cancellations WHERE line_amount > 0")
    check_count("4c", "fact_cancellations lines with a positive line_amount (must be 0; cancellations are negative)",
                positive_cancel_amounts, 0, "Sign check for the cancelled total")
    net_unrounded = Decimal(gross_unrounded) - Decimal(cancelled_unrounded)

    check_money("4d", "Gross revenue, DECIMAL, rounded to the penny", gross_unrounded, EXPECTED_GROSS,
                "Issue 003 lines 48 (Decision 6), 166, 184, 274, 378-379")
    check_money("4e", "Cancelled revenue, DECIMAL, rounded to the penny", cancelled_unrounded,
                EXPECTED_CANCELLED, "Issue 003 lines 19, 185, 274, 379")
    check_money("4f", "Net revenue, DECIMAL, rounded to the penny", net_unrounded, EXPECTED_NET,
                "Issue 003 lines 186, 274, 379")
    info("4g", "Gross revenue, DECIMAL, full precision (unrounded; reported only)", gross_unrounded,
         "Exact; no float noise")
    info("4h", "Cancelled revenue, DECIMAL, full precision (unrounded; reported only)", cancelled_unrounded,
         "Exact; no float noise")
    info("4i", "Net revenue, DECIMAL, full precision (unrounded; reported only)", net_unrounded,
         "Exact; no float noise")

    # Secondary: live silver (DOUBLE), penny-rounded. Reported, not the primary test.
    silver_gross_double = scalar("""
        SELECT SUM(line_amount) FROM silver_transactions WHERE is_valid_sale_line
    """)
    silver_cancel_double = scalar("""
        SELECT SUM(ABS(line_amount)) FROM silver_transactions
        WHERE invoice_type = 'cancellation' AND is_product_code
    """)
    silver_gross_penny = Decimal(f"{round(silver_gross_double, 2):.2f}")
    silver_cancel_penny = Decimal(f"{round(silver_cancel_double, 2):.2f}")
    silver_net_penny = Decimal(f"{round(silver_gross_double - silver_cancel_double, 2):.2f}")
    check_money("4j", "SECONDARY live silver (DOUBLE, penny-rounded): gross", silver_gross_penny,
                EXPECTED_GROSS, f"Unrounded silver gross: {silver_gross_double!r}")
    check_money("4k", "SECONDARY live silver (DOUBLE, penny-rounded): cancelled", silver_cancel_penny,
                EXPECTED_CANCELLED, f"Unrounded silver cancelled: {silver_cancel_double!r}")
    check_money("4l", "SECONDARY live silver (DOUBLE, penny-rounded): net", silver_net_penny,
                EXPECTED_NET, f"Unrounded silver net: {silver_gross_double - silver_cancel_double!r}")

    # Order figures from gold. First recorded here. Each must equal the etl/06 figure.
    total_orders_gold = scalar("""
        SELECT COUNT(DISTINCT f.invoice) FROM fact_sales f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
    """)
    check_count("4m", "total_orders from gold (FIRST RECORDED HERE; etl/06 figure, not a match test)",
                total_orders_gold, EXPECTED_TOTAL_ORDERS,
                "Issue 003 lines 39, 188, 244; equals the etl/06 figure")
    known_orders_gold = scalar("""
        SELECT COUNT(DISTINCT f.invoice) FROM fact_sales f
        INNER JOIN dim_product p ON p.product_key = f.product_key
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        INNER JOIN dim_date d ON d.date_key = f.date_key
        WHERE f.customer_key > 0
    """)
    check_count("4n", "known_customer_orders from gold (FIRST RECORDED HERE; customer_key > 0)",
                known_orders_gold, EXPECTED_KNOWN_CUSTOMER_ORDERS,
                "Issue 003 lines 39, 189, 245; equals the etl/06 figure")
    no_id_invoices_gold = scalar("""
        SELECT COUNT(DISTINCT f.invoice) FROM fact_sales f
        WHERE f.customer_key = -1
          AND f.invoice NOT IN (SELECT invoice FROM fact_sales WHERE customer_key > 0)
    """)
    check_count("4o", "Invoices with no customer ID (customer_key = -1 and no known ID on the invoice)",
                no_id_invoices_gold, EXPECTED_NO_ID_INVOICES, "Issue 003 lines 40, 246")
    check_count("4p", "Bridge: known_customer_orders + no-ID invoices (= total_orders)",
                known_orders_gold + no_id_invoices_gold, EXPECTED_TOTAL_ORDERS,
                "Issue 003 lines 41, 281")
    mixed_invoices_gold = scalar("""
        SELECT COUNT(*) FROM (
            SELECT invoice FROM fact_sales
            GROUP BY invoice
            HAVING COUNT(*) FILTER (WHERE customer_key = -1) > 0
               AND COUNT(*) FILTER (WHERE customer_key > 0) > 0
        ) t
    """)
    check_count("4q", "Invoices mixing -1 and known customer keys (must be 0)",
                mixed_invoices_gold, 0, "Issue 003 lines 40-41")
    sum_order_count = scalar("""
        SELECT CAST(COALESCE(SUM(order_count), 0) AS BIGINT) FROM dim_customer WHERE customer_key > 0
    """)
    check_count("4r", "SUM(dim_customer.order_count) where customer_key > 0",
                sum_order_count, EXPECTED_SUM_ORDER_COUNT_KNOWN, "Issue 003 lines 41-42, 282-283, 386-387")
    check_count("4s", "Gap: SUM(order_count) minus gold known_customer_orders (must be 0)",
                sum_order_count - known_orders_gold, 0, "Cross-check, issue 003 lines 282-283")

    # Known customers (customer_key > 0). Counted from fact and from dimension.
    known_customers_fact = scalar("""
        SELECT COUNT(DISTINCT f.customer_key) FROM fact_sales f
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        WHERE f.customer_key > 0
    """)
    check_count("4t", "Known customers from gold fact_sales (customer_key > 0)",
                known_customers_fact, EXPECTED_KNOWN_CUSTOMERS, "Issue 003 lines 187, 284, 381")
    known_customers_dim = scalar("SELECT COUNT(*) FROM dim_customer WHERE customer_key > 0")
    check_count("4u", "Known customers from dim_customer (customer_key > 0); -2 and -1 not counted",
                known_customers_dim, EXPECTED_KNOWN_CUSTOMERS, "Issue 003 lines 284-286")
    key_not_minus1 = scalar("SELECT COUNT(*) FROM dim_customer WHERE customer_key <> -1")
    check_count("4v", "Difference: customer_key <> -1 count minus customer_key > 0 count (the -2 row)",
                key_not_minus1 - known_customers_dim, EXPECTED_NOT_MINUS1_MINUS_GT0,
                "Issue 003 lines 284-286: the one extra key a <> -1 filter would count")
    info("4w", "Count using customer_key <> -1 (shown beside the > 0 count; includes -2)",
         key_not_minus1, "Issue 003 lines 284-286")

    # ==================================================================
    # Check 5: C-line accounting and the silver row bridge.
    # ==================================================================
    print("Check 5: C-line accounting\n")
    sales_c_lines = scalar("SELECT COUNT(*) FROM fact_sales WHERE invoice LIKE 'C%'")
    check_count("5a", "C lines in fact_sales (must be 0)", sales_c_lines, 0, "Issue 003 lines 205")
    silver_c_lines = scalar("SELECT COUNT(*) FROM silver_transactions WHERE invoice_type = 'cancellation'")
    check_count("5b", "All C lines in silver", silver_c_lines, EXPECTED_ALL_C_LINES,
                "Issue 003 lines 200, 394")
    nonproduct_c_lines = scalar("""
        SELECT COUNT(*) FROM silver_transactions
        WHERE invoice_type = 'cancellation' AND NOT is_product_code
    """)
    check_count("5c", "Non-product C lines (excluded; Decision 1)", nonproduct_c_lines,
                EXPECTED_NONPRODUCT_C_LINES, "Issue 003 lines 16, 200-201, 395")
    check_count("5d", "Accounting: fact_cancellations + non-product C lines = all C lines",
                cancel_rows + nonproduct_c_lines, silver_c_lines, "Computed from silver")
    nonproduct_c_pounds = scalar("""
        SELECT ROUND(SUM(ABS(line_amount)), 2) FROM silver_transactions
        WHERE invoice_type = 'cancellation' AND NOT is_product_code
    """)
    check_money("5e", "Non-product C lines £ (silver DOUBLE, penny-rounded; sum of |line_amount|)",
                Decimal(f"{nonproduct_c_pounds:.2f}"), EXPECTED_NONPRODUCT_C_AMOUNT,
                "Issue 003 lines 16, 200-201, 395; excluded lines are not in gold")
    excluded_sale_lines = scalar("""
        SELECT COUNT(*) FROM silver_transactions
        WHERE invoice_type = 'sale' AND NOT is_valid_sale_line
    """)
    check_count("5f", "Excluded sale lines in silver (not valid sale lines)", excluded_sale_lines,
                EXPECTED_EXCLUDED_SALE_LINES, "Issue 003 lines 207-208")
    bad_debt_lines = scalar("SELECT COUNT(*) FROM silver_transactions WHERE invoice_type = 'bad_debt'")
    check_count("5g", "Bad-debt lines in silver", bad_debt_lines, EXPECTED_BAD_DEBT_LINES,
                "Issue 003 lines 207-208")
    silver_total_lines = scalar("SELECT COUNT(*) FROM silver_transactions")
    check_count("5h", "Silver row bridge: valid sale + product C + excluded sale + non-product C + bad debt = silver total",
                sales_rows + cancel_rows + excluded_sale_lines + nonproduct_c_lines + bad_debt_lines,
                EXPECTED_SILVER_TOTAL_LINES, "Issue 003 lines 207-208, 397")

    # Non-product C lines by code (codes and pounds only; no descriptions).
    nonproduct_by_code = con.execute("""
        SELECT stock_code, COUNT(*) AS line_count, ROUND(SUM(ABS(line_amount)), 2) AS pounds
        FROM silver_transactions
        WHERE invoice_type = 'cancellation' AND NOT is_product_code
        GROUP BY stock_code
        ORDER BY pounds DESC, stock_code
    """).fetchall()
    # Explicit guard: an empty list would make the breakdown meaningless.
    assert len(nonproduct_by_code) > 0, "No non-product C codes found; expected at least one."
    lines_across_codes = sum(row[1] for row in nonproduct_by_code)
    check_count("5i", "Non-product C lines summed across the code breakdown (must equal 1,190)",
                lines_across_codes, EXPECTED_NONPRODUCT_C_LINES, "Issue 003 line 305 (reconciliation doc item 4) and line 248")
    for code, line_count, pounds in nonproduct_by_code:
        info(f"5j:{code}", f"Non-product C code {code}: lines and £ (silver)",
             f"{line_count:,} lines; £{pounds:,.2f}", "Breakdown by code, Decision 1")

    # ==================================================================
    # Check 6: Dec 2009 cohort. The customers exist in the facts and carry the flag.
    # ==================================================================
    print("Check 6: Dec 2009 cohort\n")
    cohort_fact_customers = scalar("""
        SELECT COUNT(DISTINCT f.customer_key) FROM fact_sales f
        INNER JOIN dim_customer c ON c.customer_key = f.customer_key
        WHERE c.is_cohort_excluded = TRUE
    """)
    check_count("6a", "Fact_sales customers whose dim_customer.is_cohort_excluded = TRUE",
                cohort_fact_customers, EXPECTED_COHORT_CUSTOMERS,
                "Issue 003 lines 224, 288, 398; model-reconciliation.md:25")
    cohort_dim_customers = scalar("SELECT COUNT(*) FROM dim_customer WHERE is_cohort_excluded = TRUE")
    check_count("6b", "dim_customer rows with is_cohort_excluded = TRUE", cohort_dim_customers,
                EXPECTED_COHORT_CUSTOMERS, "Issue 003 line 224")

    # ==================================================================
    # Check 7: Option B. Out-of-scope codes are absent from both facts; code bridge holds.
    # ==================================================================
    print("Check 7: Option B and code bridge\n")
    product_codes_silver = scalar("""
        SELECT COUNT(DISTINCT stock_code) FROM silver_transactions WHERE is_product_code
    """)
    check_count("7a", "Distinct product codes in silver (is_product_code, all lines)",
                product_codes_silver, EXPECTED_PRODUCT_CODES_IN_SILVER, "Issue 003 lines 240, 400-401")
    out_of_scope_total = scalar("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT stock_code FROM silver_transactions
            WHERE is_product_code
              AND stock_code NOT IN (SELECT product_key FROM dim_product)
        ) t
    """)
    check_count("7b", "Out-of-scope product codes (in silver, not in dim_product)", out_of_scope_total,
                EXPECTED_OUT_OF_SCOPE_NULL_DESC_CODES + EXPECTED_OUT_OF_SCOPE_DESCRIBED_CODES,
                "352 + 18 = 370; issue 003 lines 238-241, 400-401")
    out_of_scope_null_desc = scalar("""
        SELECT COUNT(*) FROM (
            SELECT stock_code FROM silver_transactions
            WHERE is_product_code
              AND stock_code NOT IN (SELECT product_key FROM dim_product)
            GROUP BY stock_code
            HAVING BOOL_AND(description IS NULL)
        ) t
    """)
    check_count("7c", "Out-of-scope codes with no description on any line (the 352)",
                out_of_scope_null_desc, EXPECTED_OUT_OF_SCOPE_NULL_DESC_CODES,
                "Issue 001 (352 zero-price, no-customer, NULL-description codes); issue 003 line 238")
    out_of_scope_described = scalar("""
        SELECT COUNT(*) FROM (
            SELECT stock_code FROM silver_transactions
            WHERE is_product_code
              AND stock_code NOT IN (SELECT product_key FROM dim_product)
            GROUP BY stock_code
            HAVING NOT BOOL_AND(description IS NULL)
        ) t
    """)
    check_count("7d", "Out-of-scope codes with a description on some line (the 18)",
                out_of_scope_described, EXPECTED_OUT_OF_SCOPE_DESCRIBED_CODES,
                "Team decisions 2026-11-09 (18 described codes); issue 003 line 240")
    out_of_scope_in_facts = scalar("""
        SELECT COUNT(*) FROM (
            SELECT product_key FROM fact_sales
            UNION
            SELECT product_key FROM fact_cancellations
        ) f
        WHERE f.product_key NOT IN (SELECT product_key FROM dim_product)
    """)
    check_count("7e", "Out-of-scope codes present in either fact (must be 0; the 352 and the 18)",
                out_of_scope_in_facts, 0, "Issue 003 lines 238-239, 400-401")
    distinct_fact_codes = scalar("""
        SELECT COUNT(*) FROM (
            SELECT product_key FROM fact_sales
            UNION
            SELECT product_key FROM fact_cancellations
        ) f
    """)
    check_count("7f", "Code bridge: distinct product_key across both facts = dim_product rows",
                distinct_fact_codes, EXPECTED_CODE_BRIDGE, "Issue 003 lines 240-241, 400-401")
    check_count("7g", "Code bridge arithmetic: 5,109 - 352 - 18 = 4,739",
                EXPECTED_PRODUCT_CODES_IN_SILVER - EXPECTED_OUT_OF_SCOPE_NULL_DESC_CODES
                - EXPECTED_OUT_OF_SCOPE_DESCRIBED_CODES, EXPECTED_CODE_BRIDGE,
                "Issue 003 lines 240-241, 400-401")

    # ==================================================================
    # Check 8: DECIMAL money (Decision 6). Types, lossless scale, per-row line_amount.
    # ==================================================================
    print("Check 8: DECIMAL money (Decision 6)\n")
    decimal_columns = scalar("""
        SELECT COUNT(*) FROM information_schema.columns
        WHERE table_name IN ('fact_sales', 'fact_cancellations')
          AND column_name IN ('price', 'line_amount')
          AND data_type LIKE 'DECIMAL%'
    """)
    check_count("8a", "price and line_amount are DECIMAL in both facts (count of 4)",
                decimal_columns, EXPECTED_DECIMAL_COLUMNS, "issue 003 line 48 (Decision 6); line 376")
    # 1e-9 is a data-intake implementation choice (not in the issue doc): a price is exact
    # when it is within this distance of its rounded value.
    silver_prices_not_exact = scalar(f"""
        SELECT COUNT(*) FROM silver_transactions
        WHERE ABS(price - ROUND(price, {SCALE_IN_SQL})) >= 1e-9
    """)
    check_count("8b", f"Silver prices not exact at scale {SCALE_IN_SQL} (all silver rows)",
                silver_prices_not_exact, EXPECTED_PRICES_NOT_EXACT, "issue 003 line 48 (Decision 6); lines 259-264")

    # Line-by-line alignment with silver for each fact.
    sales_alignment = con.execute(f"""
        WITH silver_numbered AS ({silver_numbered_sql("is_valid_sale_line")})
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE CAST(f.price AS DOUBLE) <> s.silver_price),
            MAX(ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount)),
            COUNT(*) FILTER (WHERE ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount) >= {LINE_AMOUNT_TOLERANCE})
        FROM fact_sales f
        JOIN silver_numbered s ON s.line_id = f.sales_line_id
    """).fetchone()
    cancel_alignment = con.execute(f"""
        WITH silver_numbered AS ({silver_numbered_sql("invoice_type = 'cancellation' AND is_product_code")})
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE CAST(f.price AS DOUBLE) <> s.silver_price),
            MAX(ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount)),
            COUNT(*) FILTER (WHERE ABS(CAST(f.line_amount AS DOUBLE) - s.silver_line_amount) >= {LINE_AMOUNT_TOLERANCE})
        FROM fact_cancellations f
        JOIN silver_numbered s ON s.line_id = f.cancellation_line_id
    """).fetchone()
    check_count("8c", "fact_sales rows matched to silver line by line (must equal rows)",
                sales_alignment[0], sales_rows, "Computed")
    check_count("8d", "fact_sales: price not exact vs silver (must be 0)",
                sales_alignment[1], EXPECTED_PRICES_NOT_EXACT, "issue 003 line 48 (Decision 6); lines 259-264")
    check_count("8e", "fact_sales: line_amount difference >= 1e-6 vs silver (must be 0)",
                sales_alignment[3], 0, f"Tolerance {LINE_AMOUNT_TOLERANCE:g}; issue 003 lines 277-279")
    info("8f", "fact_sales: max |DECIMAL line_amount - silver line_amount|",
         f"{sales_alignment[2]:.3e}", "Reported; issue 003 lines 277-279")
    check_count("8g", "fact_cancellations rows matched to silver line by line (must equal rows)",
                cancel_alignment[0], cancel_rows, "Computed")
    check_count("8h", "fact_cancellations: price not exact vs silver (must be 0)",
                cancel_alignment[1], EXPECTED_PRICES_NOT_EXACT, "issue 003 line 48 (Decision 6); lines 259-264")
    check_count("8i", "fact_cancellations: line_amount difference >= 1e-6 vs silver (must be 0)",
                cancel_alignment[3], 0, f"Tolerance {LINE_AMOUNT_TOLERANCE:g}; issue 003 lines 277-279")
    info("8j", "fact_cancellations: max |DECIMAL line_amount - silver line_amount|",
         f"{cancel_alignment[2]:.3e}", "Reported; issue 003 lines 277-279")

    # ---------------------------------------------------------------
    # Write the CSV, then print, then stop on any FAIL.
    # ---------------------------------------------------------------
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results_table = pd.DataFrame(results, columns=[
        "check_id", "check", "actual", "expected", "difference", "status", "note",
    ], dtype=str)
    results_table.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved: {OUTPUT_PATH}\n")

    # Print every check, in the same order as the CSV (no note column, to keep lines short).
    print(f"{'ID':<8}{'Check':<92}{'Actual':>24}{'Expected':>24}{'Difference':>16}  Status")
    print("-" * 170)
    for _, printed_row in results_table.iterrows():
        print(f"{printed_row['check_id']:<8}{printed_row['check'][:90]:<92}"
              f"{printed_row['actual'][:22]:>24}{printed_row['expected'][:22]:>24}"
              f"{printed_row['difference'][:14]:>16}  {printed_row['status']}")
    print()

    fail_count = int((results_table["status"] == "FAIL").sum())
    pass_count = int((results_table["status"] == "PASS").sum())
    info_count = int((results_table["status"] == "INFO").sum())
    print(f"PASS: {pass_count}   FAIL: {fail_count}   INFO: {info_count}")
    print(f"DuckDB version: {duckdb.__version__}")
    print(f"pandas version: {pd.__version__}")

    if fail_count > 0:
        failed = results_table[results_table["status"] == "FAIL"]
        for _, failed_row in failed.iterrows():
            print(f"FAIL {failed_row['check_id']}: {failed_row['check']} "
                  f"(actual {failed_row['actual']}, expected {failed_row['expected']})")
        print("\nSTOP: at least one check FAILed. Report the cause; do not adjust targets or logic.")
        sys.exit(1)
    print("\nAll gold checks PASS.")
finally:
    # Runs whether the checks passed or the script stopped early.
    con.close()
