"""
06_record_prebuild_counts.py
Read-only pre-build counts for Issue 003 (gold tables).

What it does: recomputes every figure the gold build depends on from
silver_transactions (and dim_customer where needed), compares each one with
the expected value cited in docs/issues/003-gold-tables.md, prints the results,
and writes them to data/processed/results/prebuild_counts.csv.

RULE: every VALUE in this script is computed from the database. The only
typed-in numbers are the EXPECTED targets, and each one cites its line in
docs/issues/003-gold-tables.md.

Read-only: the database is opened with read_only=True. Nothing is created,
altered or inserted in DuckDB. The only file written is the CSV.

Privacy: no customer IDs and no free-text descriptions are printed or saved.
The top 3 non-product cancellation codes are printed as codes with £ only,
because the issue asks for exactly that.

Run from the project folder: python etl/06_record_prebuild_counts.py
Exit code is 1 if any figure is a MISMATCH (the CSV is still written first).

Post-build guard (Issue 003, Decision 7b): if the -2 row or any gold table (dim_date,
fact_sales, fact_cancellations) already exists, the script prints
"post-build state; pre-build targets don't apply", exits 0, and writes no CSV, so the
previous prebuild_counts.csv is left untouched. The script still runs fully on a pre-build
database. Set REVENUE_DB_PATH to point at a copy for rebuild tests (see README).
"""
import sys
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
OUTPUT_PATH = RESULTS_DIR / "prebuild_counts.csv"

# --- Expected values (targets only; never used to compute a value) ---
# Each constant is copied from docs/issues/003-gold-tables.md (line numbers
# given). The script recomputes every figure from the database.

# Order counts. Issue 003 lines 39 (note), 188-189 (table), 244-245 (pre-build).
EXPECTED_TOTAL_ORDERS = 39520
EXPECTED_KNOWN_CUSTOMER_ORDERS = 36598
# Invoices with no customer ID on any line, and the mix checks. Issue 003 lines 40-41 and 246-247.
EXPECTED_NO_ID_INVOICES = 2922
EXPECTED_MIXED_INVOICES = 0
EXPECTED_MULTI_ID_INVOICES = 0
# Cross-check: SUM(dim_customer.order_count) over keys > 0. Issue 003 lines 41-42 and 282-283.
EXPECTED_SUM_ORDER_COUNT_KNOWN = 36598

# dim_customer. Issue 003 line 22 (5,854 after the -2 row) and line 120 (5,853 before it).
EXPECTED_DIM_CUSTOMER_ROWS = 5853
EXPECTED_DIM_CUSTOMER_MINUS2_ROWS = 0  # the -2 row is added later by etl/09; none yet

# Known customers (distinct customer_id on valid sale lines). Issue 003 line 187.
EXPECTED_KNOWN_CUSTOMERS = 5852

# Line counts. Issue 003 lines 182 (valid sale), 183 (product C), 200 (all C).
EXPECTED_VALID_SALE_LINES = 1003343
EXPECTED_PRODUCT_CANCEL_LINES = 17914
EXPECTED_ALL_C_LINES = 19104

# Non-product C lines. Issue 003 lines 16, 200-201 (count and £).
EXPECTED_NONPRODUCT_C_LINES = 1190
EXPECTED_NONPRODUCT_C_AMOUNT = 746371.78

# Top 3 non-product C codes by £. Issue 003 lines 201-202.
EXPECTED_TOP_NONPRODUCT_CODES = [
    ("M", 423299.71),
    ("AMAZONFEE", 241988.30),
    ("BANK CHARGES", 36001.49),
]

# Customer keys on product cancellation lines. Issue 003 lines 20-22 and 213.
EXPECTED_CANCEL_LINES_NULL_ID = 328
EXPECTED_CANCEL_LINES_NOT_IN_DIM = 87
EXPECTED_CANCEL_IDS_NOT_IN_DIM = 23
# Issue 003 line 219: the 328 + 87 lines together.
EXPECTED_CANCEL_LINES_COMBINED = 415
EXPECTED_CANCEL_AMOUNT_COMBINED = 7878.67

# Revenue to the penny. Issue 003 lines 184-186 (table), 378-379 (acceptance).
EXPECTED_GROSS_REVENUE = 19644510.34
EXPECTED_CANCELLED_REVENUE = 716425.97
EXPECTED_NET_REVENUE = 18928084.37

# Date window and day count. Issue 003 lines 159-160.
EXPECTED_FIRST_DATE = "2009-12-01"
EXPECTED_LAST_DATE = "2011-12-09"
EXPECTED_DAYS_IN_WINDOW = 739

# --- Connect read-only ---
# read_only=True means DuckDB refuses any write. This script only SELECTs.
con = duckdb.connect(str(DB_PATH), read_only=True)

# --- Post-build guard (Issue 003, Decision 7b) ---
# The pre-build targets only hold before the gold build. If the -2 row or any gold table
# already exists, the database is past the pre-build state. Say so, exit 0, and write no CSV,
# so the previous prebuild_counts.csv is left as it is.
gold_table_names_present = [row[0] for row in con.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'main'
      AND table_name IN ('dim_date', 'fact_sales', 'fact_cancellations')
    ORDER BY table_name
""").fetchall()]
minus2_rows_present = con.execute(
    "SELECT COUNT(*) FROM dim_customer WHERE customer_key = -2"
).fetchone()[0]
if minus2_rows_present > 0 or gold_table_names_present:
    print("post-build state; pre-build targets don't apply")
    print(f"  -2 rows in dim_customer: {minus2_rows_present}")
    print(f"  gold tables present: {', '.join(gold_table_names_present) or 'none'}")
    print("  No CSV written. The previous prebuild_counts.csv is left untouched.")
    con.close()
    sys.exit(0)


def scalar(sql):
    """Run a query that returns one value and give that value back."""
    return con.execute(sql).fetchone()[0]


# One row per figure. Filled below, then written to CSV and printed.
# All cells are text, so the CSV shows exactly the formatting described here.
results_rows = []


def format_expected(expected, kind):
    """Format an expected constant for display. None stays blank."""
    if expected is None:
        return ""
    if kind == "count":
        return str(int(expected))
    if kind in ("money", "money_unrounded"):
        return f"{expected:.2f}"
    return str(expected)


def record_figure(figure, value, expected=None, kind="count"):
    """Add one figure to the results and compare it with its expected value.

    kind = "count":            whole number, compared exactly.
                               Value and difference are plain integers (e.g. 0).
    kind = "money":            pounds, rounded to the penny before comparing.
                               Value and difference are 2-decimal text (e.g. 0.00).
                               This row decides MATCH or MISMATCH.
    kind = "money_unrounded":  pounds at full precision (repr, no rounding).
                               The difference is shown at full precision.
                               This row never decides a pass (INFO); the rounded row does.
    kind = "text":             must match exactly (codes and dates).
    kind = "info":             no expected value in the issue doc; reported only.
    """
    expected_text = format_expected(expected, kind)

    if kind == "count" and expected is not None:
        difference = int(value) - int(expected)
        value_text = str(int(value))
        difference_text = str(difference)
        status = "MATCH" if difference == 0 else "MISMATCH"

    elif kind == "count":
        value_text = str(int(value))
        difference_text = ""
        status = "INFO"

    elif kind == "money" and expected is not None:
        # Round the computed value to the penny, then compare with the target.
        # "+ 0.0" turns a -0.0 result into 0.0 so the text never shows "-0.00".
        rounded_value = round(float(value), 2)
        difference = round(rounded_value - expected, 2) + 0.0
        value_text = f"{rounded_value:.2f}"
        difference_text = f"{difference:.2f}"
        status = "MATCH" if difference == 0 else "MISMATCH"

    elif kind == "money":
        value_text = f"{round(float(value), 2):.2f}"
        difference_text = ""
        status = "INFO"

    elif kind == "money_unrounded":
        # Full precision: repr gives the shortest text that reads back as the same float.
        value_text = repr(float(value))
        if expected is None:
            difference_text = ""
        else:
            difference_text = repr(float(value) - expected)
        status = "INFO"

    elif kind == "text":
        value_text = str(value)
        difference_text = ""
        status = "MATCH" if expected is not None and value == expected else (
            "INFO" if expected is None else "MISMATCH")

    else:
        value_text = str(value)
        difference_text = ""
        status = "INFO"

    results_rows.append({
        "figure": figure,
        "value": value_text,
        "expected": expected_text,
        "difference": difference_text,
        "match": status,
    })


# --- Section 1: order counts (Decision 3) ---
# Valid sale lines are always non-C invoices (invoice_type = 'sale'), so this is
# the distinct non-C invoices on valid sale lines, all customer keys.
total_orders = scalar("""
    SELECT COUNT(DISTINCT invoice)
    FROM silver_transactions
    WHERE is_valid_sale_line
""")
record_figure("total_orders (distinct invoices on valid sale lines)",
              total_orders, EXPECTED_TOTAL_ORDERS)

# Same count, but only invoices with a known customer ID on the line.
known_customer_orders = scalar("""
    SELECT COUNT(DISTINCT invoice)
    FROM silver_transactions
    WHERE is_valid_sale_line
      AND customer_id IS NOT NULL
""")
record_figure("known_customer_orders (same, customer_id NOT NULL)",
              known_customer_orders, EXPECTED_KNOWN_CUSTOMER_ORDERS)

# --- Section 2: customer IDs per invoice (valid sale lines only) ---
# One row per invoice: how many of its valid lines have an ID, and how many
# different IDs it has. Then count invoices in each group.
invoice_id_summary = con.execute("""
    WITH valid_invoice_summary AS (
        SELECT
            invoice,
            COUNT(*)                    AS n_lines,
            COUNT(customer_id)          AS n_lines_with_id,
            COUNT(DISTINCT customer_id) AS n_distinct_ids
        FROM silver_transactions
        WHERE is_valid_sale_line
        GROUP BY invoice
    )
    SELECT
        COUNT(*) FILTER (WHERE n_lines_with_id = 0)                                   AS no_id_invoices,
        COUNT(*) FILTER (WHERE n_lines_with_id > 0 AND n_lines_with_id < n_lines)     AS mixed_invoices,
        COUNT(*) FILTER (WHERE n_distinct_ids > 1)                                    AS multi_id_invoices
    FROM valid_invoice_summary
""").fetchone()
no_id_invoices, mixed_invoices, multi_id_invoices = invoice_id_summary

record_figure("Invoices with no customer ID on any valid sale line",
              no_id_invoices, EXPECTED_NO_ID_INVOICES)
record_figure("Invoices mixing missing and known customer IDs",
              mixed_invoices, EXPECTED_MIXED_INVOICES)
record_figure("Invoices with more than one customer ID",
              multi_id_invoices, EXPECTED_MULTI_ID_INVOICES)

# Bridge: the two groups must add up to total_orders.
record_figure("Bridge: known_customer_orders + no-ID invoices (= total_orders)",
              known_customer_orders + no_id_invoices, EXPECTED_TOTAL_ORDERS)

# --- Section 3: dim_customer checks ---
# Sum of order_count over known customers (customer_key > 0). Should equal
# known_customer_orders, since order_count counts distinct invoices per customer.
sum_order_count_known = scalar("""
    SELECT COALESCE(SUM(order_count), 0)
    FROM dim_customer
    WHERE customer_key > 0
""")
record_figure("SUM(dim_customer.order_count) where customer_key > 0",
              sum_order_count_known, EXPECTED_SUM_ORDER_COUNT_KNOWN)

# Total rows in dim_customer: the original 5,853 (one per customer plus Unknown).
dim_customer_rows = scalar("SELECT COUNT(*) FROM dim_customer")
record_figure("dim_customer row count", dim_customer_rows, EXPECTED_DIM_CUSTOMER_ROWS)

# The -2 row ("cancellations only") must not exist yet; etl/09 adds it later.
dim_customer_minus2_rows = scalar("SELECT COUNT(*) FROM dim_customer WHERE customer_key = -2")
record_figure("dim_customer rows with customer_key = -2 (must be 0 before etl/09)",
              dim_customer_minus2_rows, EXPECTED_DIM_CUSTOMER_MINUS2_ROWS)

# Info only: the Unknown (-1) row. sql/02 defines exactly one.
dim_customer_minus1_rows = scalar("SELECT COUNT(*) FROM dim_customer WHERE customer_key = -1")
record_figure("dim_customer rows with customer_key = -1 (Unknown)", dim_customer_minus1_rows)

# Known customers: distinct customer IDs on valid sale lines.
known_customers = scalar("""
    SELECT COUNT(DISTINCT customer_id)
    FROM silver_transactions
    WHERE is_valid_sale_line
      AND customer_id IS NOT NULL
""")
record_figure("Known customers (distinct customer_id on valid sale lines)",
              known_customers, EXPECTED_KNOWN_CUSTOMERS)

# --- Section 4: line counts ---
# Valid sale lines: the revenue lines.
valid_sale_lines = scalar("SELECT COUNT(*) FROM silver_transactions WHERE is_valid_sale_line")
record_figure("Valid sale lines", valid_sale_lines, EXPECTED_VALID_SALE_LINES)

# Product cancellation lines: the lines that go to fact_cancellations.
product_cancel_lines = scalar("""
    SELECT COUNT(*)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND is_product_code
""")
record_figure("Product cancellation lines (C, is_product_code)",
              product_cancel_lines, EXPECTED_PRODUCT_CANCEL_LINES)

# All C lines, whatever the code.
all_c_lines = scalar("""
    SELECT COUNT(*)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
""")
record_figure("All C (cancellation) lines", all_c_lines, EXPECTED_ALL_C_LINES)

# Non-product C lines: the ones excluded from the gold facts (Decision 1).
nonproduct_c_lines = scalar("""
    SELECT COUNT(*)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND NOT is_product_code
""")
record_figure("Non-product C lines (count)", nonproduct_c_lines, EXPECTED_NONPRODUCT_C_LINES)

# £ of the same lines. Adjustments are negative in the file, so use the absolute value.
nonproduct_c_amount = scalar("""
    SELECT COALESCE(SUM(ABS(line_amount)), 0)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND NOT is_product_code
""")
record_figure("Non-product C lines (£, sum of |line_amount|)",
              nonproduct_c_amount, EXPECTED_NONPRODUCT_C_AMOUNT, kind="money")

# Bridge check: product + non-product C lines must equal all C lines. This catches
# a NULL is_product_code, which NOT would silently skip.
record_figure("Bridge: product C lines + non-product C lines (= all C lines)",
              product_cancel_lines + nonproduct_c_lines, EXPECTED_ALL_C_LINES)

# Top 3 non-product C codes by £. Codes and £ only (no descriptions).
top_nonproduct_codes = con.execute("""
    SELECT
        stock_code,
        SUM(ABS(line_amount)) AS amount_pounds
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND NOT is_product_code
    GROUP BY stock_code
    ORDER BY amount_pounds DESC, stock_code
    LIMIT 3
""").fetchall()

# Compare each rank's code and £ with the expected list.
for rank_number, ((code, amount), (expected_code, expected_amount)) in enumerate(
        zip(top_nonproduct_codes, EXPECTED_TOP_NONPRODUCT_CODES), start=1):
    record_figure(f"Top non-product C code #{rank_number} (code)",
                  code, expected_code, kind="text")
    record_figure(f"Top non-product C code #{rank_number} (£)",
                  amount, expected_amount, kind="money")

# --- Section 5: customer keys on product cancellation lines ---
# Lines with no customer ID. These become -1 in fact_cancellations.
cancel_lines_null_id = scalar("""
    SELECT COUNT(*)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND is_product_code
      AND customer_id IS NULL
""")
record_figure("Product cancellation lines with NULL customer_id",
              cancel_lines_null_id, EXPECTED_CANCEL_LINES_NULL_ID)

# Lines with an ID that is not in dim_customer. These become -2 in fact_cancellations.
# NOT EXISTS is used because it is safe when the key column holds NULLs.
cancel_lines_not_in_dim, cancel_ids_not_in_dim = con.execute("""
    SELECT
        COUNT(*),
        COUNT(DISTINCT s.customer_id)
    FROM silver_transactions s
    WHERE s.invoice_type = 'cancellation'
      AND s.is_product_code
      AND s.customer_id IS NOT NULL
      AND NOT EXISTS (
          SELECT 1 FROM dim_customer d WHERE d.customer_key = s.customer_id
      )
""").fetchone()
record_figure("Product cancellation lines whose customer_id is not in dim_customer",
              cancel_lines_not_in_dim, EXPECTED_CANCEL_LINES_NOT_IN_DIM)
# Only the count of distinct IDs is printed, never the IDs themselves.
record_figure("Distinct customer IDs on those lines (count only, IDs not shown)",
              cancel_ids_not_in_dim, EXPECTED_CANCEL_IDS_NOT_IN_DIM)

# Both groups together: the 415 lines and their £.
cancel_lines_combined = cancel_lines_null_id + cancel_lines_not_in_dim
record_figure("Product cancellation lines with NULL ID or ID not in dim_customer (combined)",
              cancel_lines_combined, EXPECTED_CANCEL_LINES_COMBINED)

cancel_amount_combined = scalar("""
    SELECT COALESCE(SUM(ABS(s.line_amount)), 0)
    FROM silver_transactions s
    WHERE s.invoice_type = 'cancellation'
      AND s.is_product_code
      AND (
          s.customer_id IS NULL
          OR NOT EXISTS (
              SELECT 1 FROM dim_customer d WHERE d.customer_key = s.customer_id
          )
      )
""")
record_figure("Combined £ of those cancellation lines (sum of |line_amount|)",
              cancel_amount_combined, EXPECTED_CANCEL_AMOUNT_COMBINED, kind="money")

# --- Section 6: revenue ---
# Every value below is computed from the database. Nothing is typed in.
# Gross: sum of line_amount (quantity x price) over valid sale lines.
gross_unrounded = scalar("""
    SELECT COALESCE(SUM(line_amount), 0)
    FROM silver_transactions
    WHERE is_valid_sale_line
""")
# Cancelled: sum of |line_amount| over product C lines (positive amount).
cancelled_unrounded = scalar("""
    SELECT COALESCE(SUM(ABS(line_amount)), 0)
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND is_product_code
""")
# Net: gross minus cancelled, computed on unrounded values, rounded only for the penny row.
net_unrounded = float(gross_unrounded) - float(cancelled_unrounded)

# For each of gross, cancelled and net: one penny-rounded row (this row decides
# MATCH or MISMATCH) and one full-precision row (reported; never decides a pass).
record_figure("Gross revenue (£, rounded to the penny)",
              gross_unrounded, EXPECTED_GROSS_REVENUE, kind="money")
record_figure("Gross revenue (£, unrounded, full precision; INFO)",
              gross_unrounded, EXPECTED_GROSS_REVENUE, kind="money_unrounded")

record_figure("Cancelled revenue (£, rounded to the penny)",
              cancelled_unrounded, EXPECTED_CANCELLED_REVENUE, kind="money")
record_figure("Cancelled revenue (£, unrounded, full precision; INFO)",
              cancelled_unrounded, EXPECTED_CANCELLED_REVENUE, kind="money_unrounded")

record_figure("Net revenue (£, rounded to the penny)",
              net_unrounded, EXPECTED_NET_REVENUE, kind="money")
record_figure("Net revenue (£, unrounded, full precision; INFO)",
              net_unrounded, EXPECTED_NET_REVENUE, kind="money_unrounded")

# --- Section 7: date window ---
# First and last invoice dates across all silver lines, by calendar date.
first_date_text, last_date_text = con.execute("""
    SELECT
        CAST(MIN(CAST(invoice_ts AS DATE)) AS VARCHAR),
        CAST(MAX(CAST(invoice_ts AS DATE)) AS VARCHAR)
    FROM silver_transactions
""").fetchone()
record_figure("First invoice date in silver (all lines)",
              first_date_text, EXPECTED_FIRST_DATE, kind="text")
record_figure("Last invoice date in silver (all lines)",
              last_date_text, EXPECTED_LAST_DATE, kind="text")

# Days in the window, both ends included: last - first + 1. Computed from the
# dates above, so the day count is not typed in by hand.
first_date_value = pd.Timestamp(first_date_text)
last_date_value = pd.Timestamp(last_date_text)
days_in_window = (last_date_value - first_date_value).days + 1
record_figure("Days from first to last invoice date, inclusive",
              days_in_window, EXPECTED_DAYS_IN_WINDOW)

con.close()

# --- Write the CSV and print the results ---
# Create the results folder if it is missing. It is git-ignored (projects/*/data/processed/*).
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Every column is text, so pandas writes the formatting above unchanged.
results_table = pd.DataFrame(results_rows, columns=[
    "figure", "value", "expected", "difference", "match",
], dtype=str)
results_table.to_csv(OUTPUT_PATH, index=False)

# Console: same text as the CSV, lined up in columns.
print("Pre-build counts (read-only; no tables created or changed)\n")
print(f"{'Figure':<80}{'Value':>22}{'Expected':>18}{'Difference':>26}  Status")
print("-" * 150)
for row in results_rows:
    print(f"{row['figure']:<80}{row['value']:>22}{row['expected']:>18}"
          f"{row['difference']:>26}  {row['match']}")

mismatch_count = int((results_table["match"] == "MISMATCH").sum())
match_count = int((results_table["match"] == "MATCH").sum())
info_count = int((results_table["match"] == "INFO").sum())
print(f"\nMATCH: {match_count}   MISMATCH: {mismatch_count}   INFO: {info_count}")
print(f"Saved: {OUTPUT_PATH}")

# Library versions that matter for this build (CLAUDE.md section 5).
print(f"DuckDB version: {duckdb.__version__}")
print(f"pandas version: {pd.__version__}")

# Stop loudly on any mismatch. The CSV is already written, so the mismatch is on record.
if mismatch_count > 0:
    print("\nSTOP: at least one figure is a MISMATCH. Do not build until it is explained.")
    sys.exit(1)
