"""
03_check_voucher_line.py
One gift voucher (£) line passed as a valid sale in silver_transactions.
Shows every stock code used by '£' descriptions and whether each one
is flagged as a product, so we can see which code escaped the exclude list.
Run from the project folder: python analysis/03_check_voucher_line.py
"""
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"
con = duckdb.connect(str(DB_PATH), read_only=True)

# 1. Every stock code behind a '£' description, with its flags
print("Stock codes used by '£' descriptions:")
print(f"  {'stock_code':<20}{'is_product':<12}{'valid_lines':>12}{'all_lines':>12}")
for code, is_prod, valid_n, all_n in con.execute("""
    SELECT
        stock_code,
        is_product_code,
        COUNT(*) FILTER (WHERE is_valid_sale_line) AS valid_lines,
        COUNT(*) AS all_lines
    FROM silver_transactions
    WHERE description LIKE '%£%'
    GROUP BY stock_code, is_product_code
    ORDER BY stock_code
""").fetchall():
    print(f"  {code:<20}{str(is_prod):<12}{valid_n:>12,}{all_n:>12,}")

# 2. The full detail of the line that got through
print("\nThe valid voucher line(s):")
for row in con.execute("""
    SELECT invoice, stock_code, description, quantity, price,
           invoice_ts, customer_id, country
    FROM silver_transactions
    WHERE description LIKE '%£%' AND is_valid_sale_line
""").fetchall():
    print(f"  {row}")

con.close()
