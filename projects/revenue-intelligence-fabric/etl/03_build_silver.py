"""
03_build_silver.py
Runs sql/01_clean_transactions.sql against DuckDB, then reconciles
silver row counts back to bronze.
Run from the project folder: python etl/03_build_silver.py
"""
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"
SQL_PATH = PROJECT_DIR / "sql" / "01_clean_transactions.sql"

# Not read-only this time: we're creating a table
con = duckdb.connect(str(DB_PATH))

# Read the SQL file and run it as-is
con.execute(SQL_PATH.read_text(encoding="utf-8"))
print("Built silver_transactions\n")


def count(query):
    """Run a query that returns one number and give back that number."""
    return con.execute(query).fetchone()[0]


# --- Reconciliation: bronze -> silver ---
bronze_total = count("SELECT COUNT(*) FROM bronze_online_retail")

after_overlap = count("""
    SELECT COUNT(*) FROM bronze_online_retail
    WHERE (source_sheet = 'Year 2009-2010'
           AND CAST(InvoiceDate AS TIMESTAMP) <  TIMESTAMP '2010-12-10 00:00:00')
       OR (source_sheet = 'Year 2010-2011'
           AND CAST(InvoiceDate AS TIMESTAMP) >= TIMESTAMP '2010-12-10 00:00:00')
""")

silver_total = count("SELECT COUNT(*) FROM silver_transactions")

# Expected values come from the bronze DQ log
print(f"{'Bronze rows':<40}{bronze_total:>12,}   expected 1,067,371")
print(f"{'After overlap rule':<40}{after_overlap:>12,}   expected 1,044,848 (minus 22,523)")
print(f"{'Silver rows (after dedupe)':<40}{silver_total:>12,}   expected 1,033,036 (minus 34,335)")

# --- Breakdown by invoice type ---
print("\nSilver rows by invoice type:")
for invoice_type, n in con.execute("""
    SELECT invoice_type, COUNT(*) FROM silver_transactions
    GROUP BY invoice_type ORDER BY invoice_type
""").fetchall():
    print(f"  {invoice_type:<20}{n:>12,}")

# --- Valid sale lines and missing customers ---
valid = count("SELECT COUNT(*) FROM silver_transactions WHERE is_valid_sale_line")
valid_no_cust = count("""
    SELECT COUNT(*) FROM silver_transactions
    WHERE is_valid_sale_line AND customer_id IS NULL
""")
print(f"\n{'Valid sale lines':<40}{valid:>12,}")
print(f"{'  ...of which missing customer_id':<40}{valid_no_cust:>12,}")

# --- Why were sale lines excluded? ---
# A line can fail more than one rule (e.g. quantity <= 0 AND price = 0).
# The CASE assigns each line ONE reason (the first match), so these
# counts add up exactly to the excluded total with no double counting.
print("\nExcluded sale lines by reason (first matching rule):")
for reason, n in con.execute("""
    SELECT
        CASE
            WHEN NOT is_product_code THEN 'non-product code'
            WHEN quantity <= 0       THEN 'quantity <= 0'
            WHEN price <= 0          THEN 'price <= 0'
        END AS reason,
        COUNT(*) AS n
    FROM silver_transactions
    WHERE invoice_type = 'sale' AND NOT is_valid_sale_line
    GROUP BY reason
    ORDER BY n DESC
""").fetchall():
    print(f"  {reason:<25}{n:>12,}")

excluded = count("""
    SELECT COUNT(*) FROM silver_transactions
    WHERE invoice_type = 'sale' AND NOT is_valid_sale_line
""")
print(f"  {'TOTAL':<25}{excluded:>12,}   expected 10,583 (1,013,926 - 1,003,343)")

# --- Close the loop on 6e: do the '£' gift vouchers get excluded? ---
voucher_kept = count("""
    SELECT COUNT(*) FROM silver_transactions
    WHERE description LIKE '%£%' AND is_valid_sale_line
""")
print(f"\n{'Gift voucher (£) lines still valid':<40}{voucher_kept:>12,}   expected 0")

con.close()