"""
02_dq_checks_bronze.py
----------------------
Runs data quality (DQ) checks on the bronze table and writes the
results to docs/data-quality-log.md.

Each check compares a count from bronze against the number found
earlier in the raw profile (docs/data-profile-raw.md), when one exists.

Run from the project folder:
    python etl/02_dq_checks_bronze.py
"""

from datetime import datetime
from pathlib import Path
import duckdb

# ---------------------------------------------------------------
# 1. File locations
# ---------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"
LOG_PATH = PROJECT_DIR / "docs" / "data-quality-log.md"

# read_only=True: this script only looks at data, never changes it
con = duckdb.connect(str(DB_PATH), read_only=True)

# Short name for the table, so the SQL below stays readable
T = "bronze_online_retail"

# Non-product stock codes from the profile (case matters: "M" and "m"
# are both listed). gift_0001_* codes are handled separately below.
NON_PRODUCT_CODES = [
    "POST", "DOT", "M", "m", "C2", "D", "S", "BANK CHARGES", "ADJUST",
    "AMAZONFEE", "PADS", "CRUK", "B", "TEST001",
]
# Turn the Python list into SQL text: 'POST', 'DOT', ...
codes_sql = ", ".join(f"'{c}'" for c in NON_PRODUCT_CODES)

# ---------------------------------------------------------------
# 2. The checks
# ---------------------------------------------------------------
# Each check is: (name, SQL that returns ONE number, expected or None)
# expected = None means the profile didn't record a number for it,
# so we just log what we find.
CHECKS = [
    (
        "Total rows",
        f"SELECT COUNT(*) FROM {T}",
        1_067_371,
    ),
    (
        "Overlap rows (Dec 1-9, 2010) in sheet 'Year 2009-2010'",
        f"""SELECT COUNT(*) FROM {T}
            WHERE source_sheet = 'Year 2009-2010'
              AND CAST(InvoiceDate AS TIMESTAMP) >= TIMESTAMP '2010-12-01'
              AND CAST(InvoiceDate AS TIMESTAMP) <  TIMESTAMP '2010-12-10'""",
        None,
    ),
    (
        "Overlap rows (Dec 1-9, 2010) in sheet 'Year 2010-2011'",
        f"""SELECT COUNT(*) FROM {T}
            WHERE source_sheet = 'Year 2010-2011'
              AND CAST(InvoiceDate AS TIMESTAMP) >= TIMESTAMP '2010-12-01'
              AND CAST(InvoiceDate AS TIMESTAMP) <  TIMESTAMP '2010-12-10'""",
        None,
    ),
    (
        # Exact duplicate = same values in all 8 source columns.
        # source_sheet is left out on purpose, so overlap copies count
        # as duplicates (the profile said its number includes overlap).
        # Duplicates = total rows minus distinct rows.
        "Exact duplicate rows (8 source columns, incl. overlap)",
        f"""SELECT COUNT(*) - (
                SELECT COUNT(*) FROM (
                    SELECT DISTINCT Invoice, StockCode, Description, Quantity,
                           InvoiceDate, Price, "Customer ID", Country
                    FROM {T}
                )
            )
            FROM {T}""",
        34_335,
    ),
    (
        "Cancellation rows (Invoice starts with 'C')",
        f"SELECT COUNT(*) FROM {T} WHERE Invoice LIKE 'C%'",
        19_494,
    ),
    (
        "Bad-debt adjustment rows (Invoice starts with 'A')",
        f"SELECT COUNT(*) FROM {T} WHERE Invoice LIKE 'A%'",
        6,
    ),
    (
        # regexp_full_match checks the WHOLE value is digits only
        "Invoices that are not digits, 'C...', or 'A...' (should be 0)",
        f"""SELECT COUNT(*) FROM {T}
            WHERE NOT regexp_full_match(Invoice, '[0-9]+')
              AND Invoice NOT LIKE 'C%'
              AND Invoice NOT LIKE 'A%'""",
        0,
    ),
    (
        "Rows missing Customer ID",
        f'SELECT COUNT(*) FROM {T} WHERE "Customer ID" IS NULL',
        None,
    ),
    (
        # TRY_CAST returns NULL instead of crashing when a value
        # can't be converted, so we can count the bad ones.
        "Quantity values that fail to convert to a number (should be 0)",
        f"""SELECT COUNT(*) FROM {T}
            WHERE Quantity IS NOT NULL
              AND TRY_CAST(Quantity AS INTEGER) IS NULL""",
        0,
    ),
    (
        "Price values that fail to convert to a number (should be 0)",
        f"""SELECT COUNT(*) FROM {T}
            WHERE Price IS NOT NULL
              AND TRY_CAST(Price AS DECIMAL(18, 2)) IS NULL""",
        0,
    ),
    (
        "InvoiceDate values that fail to convert to a timestamp (should be 0)",
        f"""SELECT COUNT(*) FROM {T}
            WHERE InvoiceDate IS NOT NULL
              AND TRY_CAST(InvoiceDate AS TIMESTAMP) IS NULL""",
        0,
    ),
    (
        "Non-cancellation rows with Quantity <= 0",
        f"""SELECT COUNT(*) FROM {T}
            WHERE Invoice NOT LIKE 'C%'
              AND TRY_CAST(Quantity AS INTEGER) <= 0""",
        3_457,
    ),
    (
        "Rows with Price <= 0",
        f"SELECT COUNT(*) FROM {T} WHERE TRY_CAST(Price AS DECIMAL(18, 2)) <= 0",
        None,
    ),
    (
        "Rows with non-product stock codes (list + gift_0001_*)",
        f"""SELECT COUNT(*) FROM {T}
            WHERE StockCode IN ({codes_sql})
               OR starts_with(StockCode, 'gift_0001_')""",
        None,
    ),
    (
        "Rows with DCGS* stock codes (real products: KEEP)",
        f"SELECT COUNT(*) FROM {T} WHERE starts_with(StockCode, 'DCGS')",
        None,
    ),
    (
        "Descriptions with the encoding glitch 'Â£'",
        f"SELECT COUNT(*) FROM {T} WHERE Description LIKE '%Â£%'",
        None,
    ),
]

# ---------------------------------------------------------------
# 3. Run the checks
# ---------------------------------------------------------------
results = []  # will hold (name, actual, expected, status)

for name, sql, expected in CHECKS:
    actual = con.execute(sql).fetchone()[0]

    # Status: PASS if it matches the profile, CHECK if it doesn't,
    # INFO if there was no number to compare against.
    if expected is None:
        status = "INFO"
    elif actual == expected:
        status = "PASS"
    else:
        status = "CHECK"

    results.append((name, actual, expected, status))

# Also grab the date range, as a sanity check on the whole table
min_date, max_date = con.execute(f"""
    SELECT MIN(CAST(InvoiceDate AS TIMESTAMP)),
           MAX(CAST(InvoiceDate AS TIMESTAMP))
    FROM {T}
""").fetchone()

con.close()

# ---------------------------------------------------------------
# 4. Print results to the terminal
# ---------------------------------------------------------------
print(f"{'Status':<7} {'Actual':>12} {'Expected':>12}  Check")
for name, actual, expected, status in results:
    exp_text = f"{expected:,}" if expected is not None else "-"
    print(f"{status:<7} {actual:>12,} {exp_text:>12}  {name}")
print(f"\nDate range: {min_date} to {max_date}")

# ---------------------------------------------------------------
# 5. Write the markdown log
# ---------------------------------------------------------------
run_time = datetime.now().strftime("%Y-%m-%d %H:%M")

lines = [
    "# Data quality log",
    "",
    "## Bronze layer checks",
    "",
    f"- Run: {run_time}",
    "- Table: `bronze_online_retail` (local DuckDB, all columns loaded as text)",
    "- Script: `etl/02_dq_checks_bronze.py`",
    "- Expected values come from `docs/data-profile-raw.md`.",
    f"- Date range: {min_date} to {max_date}",
    "",
    "| Check | Actual | Expected | Status |",
    "|---|---:|---:|---|",
]
for name, actual, expected, status in results:
    exp_text = f"{expected:,}" if expected is not None else "-"
    lines.append(f"| {name} | {actual:,} | {exp_text} | {status} |")

lines += [
    "",
    "Status key: PASS = matches profile; CHECK = differs from profile, "
    "investigate; INFO = no profile number to compare.",
    "",
]

LOG_PATH.write_text("\n".join(lines), encoding="utf-8")
print(f"\nLog written to: {LOG_PATH}")