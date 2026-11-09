"""
05_build_dim_product.py
Runs sql/03_dim_product.sql against DuckDB, then checks dim_product:
unique keys, coverage of sale and cancellation lines, description variety,
and codes that differ only by upper/lower case.
Scope (Option B, team/decisions.md, 2026-11-09): dim_product holds one row
per product code on a valid sale line or a product cancellation line
(is_product_code = TRUE). Codes on other lines are not in the dim.
Run from the project folder: python etl/05_build_dim_product.py
"""
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"
SQL_PATH = PROJECT_DIR / "sql" / "03_dim_product.sql"

# Raw-profile basis for the description-variety share. Same basis as
# analysis/05_check_unknown_products.py section 9ii (and the profile in
# analysis/00_profile_raw.py section 8): all bronze rows, no dedupe, raw key
# TRIM(StockCode) matching ^\d{5}, TRIM(Description) with NULL not counted,
# all line types. A raw string keeps the regex backslash intact for DuckDB.
RAW_BASIS_SQL = r"""
WITH
raw_product_lines AS (
    SELECT TRIM(StockCode) AS stock_code_raw, TRIM(Description) AS description
    FROM bronze_online_retail
    WHERE regexp_matches(TRIM(StockCode), '^\d{5}')
),
raw_codes AS (
    SELECT
        stock_code_raw,
        COUNT(DISTINCT description) AS n_descriptions
    FROM raw_product_lines
    GROUP BY 1
)
SELECT
    COUNT(*) FILTER (WHERE n_descriptions >= 2) AS numerator,
    COUNT(*)                                    AS denominator
FROM raw_codes
"""

# Open the connection and always close it, even if a check fails below.
con = duckdb.connect(str(DB_PATH))
try:
    # Build the dim from the SQL file
    con.execute(SQL_PATH.read_text(encoding="utf-8"))
    print("Built dim_product\n")

    def count(query):
        """Run a query that returns one number and give back that number."""
        return con.execute(query).fetchone()[0]

    # --- Structure ---
    # Row count and key count of the dim. They must match: one row per key.
    dim_rows = count("SELECT COUNT(*) FROM dim_product")
    distinct_keys = count("SELECT COUNT(DISTINCT product_key) FROM dim_product")
    print(f"{'Dim rows':<48}{dim_rows:>10,}")
    print(f"{'Distinct keys (must equal dim rows)':<48}{distinct_keys:>10,}")

    # --- Coverage: every product line must find its code in the dim ---
    # NOT EXISTS, not NOT IN: if the dim's key column ever held a NULL, NOT IN would
    # return no rows at all and this check would pass silently. NOT EXISTS is
    # NULL-safe. 0 means every line can link to a dim row.
    missing_valid = count("""
        SELECT COUNT(*) FROM silver_transactions s
        WHERE s.is_valid_sale_line
          AND NOT EXISTS (
              SELECT 1 FROM dim_product d WHERE d.product_key = s.stock_code
          )
    """)
    missing_cancel = count("""
        SELECT COUNT(*) FROM silver_transactions s
        WHERE s.invoice_type = 'cancellation' AND s.is_product_code
          AND NOT EXISTS (
              SELECT 1 FROM dim_product d WHERE d.product_key = s.stock_code
          )
    """)
    print(f"{'Valid sale lines with no dim match':<48}{missing_valid:>10,}   expected 0")
    print(f"{'Product cancellation lines with no dim match':<48}{missing_cancel:>10,}   expected 0")

    # --- Description variety ---
    # Share of dim codes with 2+ descriptions, on the dim's own scope lines
    multi_desc = count("SELECT COUNT(*) FROM dim_product WHERE n_descriptions >= 2")
    unknown_desc = count("SELECT COUNT(*) FROM dim_product WHERE description = 'Unknown description'")
    no_sales = count("SELECT COUNT(*) FROM dim_product WHERE NOT has_valid_sales")
    print(f"\n{'Codes with 2+ descriptions':<48}{multi_desc:>10,}   "
          f"({multi_desc / dim_rows:.1%} of dim_product codes, dim scope lines)")

    # Raw-profile basis, computed from bronze (not hard-coded). Numerator and
    # denominator are printed so the share can be checked by hand.
    raw_numerator, raw_denominator = con.execute(RAW_BASIS_SQL).fetchone()
    raw_share = raw_numerator / raw_denominator
    print(f"{'Raw-profile basis: codes with 2+ descriptions':<48}{raw_numerator:>10,}"
          f"   of {raw_denominator:,} raw codes = {raw_share:.1%}"
          f"  (bronze, all rows; analysis/05 section 9ii)")

    print(f"{'Codes with Unknown description':<48}{unknown_desc:>10,}")
    print(f"{'Codes only on cancellations (no valid sales)':<48}{no_sales:>10,}")

    # --- Guard: codes that differ only by case (e.g. 85123A vs 85123a) ---
    # sql/01 upper-cases stock_code (UPPER(TRIM(StockCode))), so each product is
    # one code in silver and one row in dim_product. Expected 0 today. If this
    # is not 0, the upper-casing was probably removed from sql/01, and one
    # product would be split across two dim rows.
    case_dupes = count("""
        SELECT COUNT(*) FROM (
            SELECT UPPER(product_key) FROM dim_product
            GROUP BY UPPER(product_key)
            HAVING COUNT(*) > 1
        ) t
    """)
    print(f"{'Code groups differing only by case':<48}{case_dupes:>10,}   expected 0")
    # Stop the run loudly if the guard fails, so the regression is not missed.
    # The finally block still closes the connection.
    assert case_dupes == 0, (
        f"{case_dupes} code groups differ only by case in dim_product. "
        "Check that sql/01 still upper-cases stock_code."
    )

    # --- Eyeball check: the 3 codes with the most descriptions ---
    # Shows every description and its counts, with the winner marked
    print("\nTop 3 codes by number of descriptions (* = chosen):")
    for (code,) in con.execute("""
        SELECT product_key FROM dim_product
        ORDER BY n_descriptions DESC, product_key LIMIT 3
    """).fetchall():
        chosen = con.execute(
            "SELECT description FROM dim_product WHERE product_key = ?", [code]
        ).fetchone()[0]
        print(f"\n  {code}")
        # Same lines as product_lines in sql/03_dim_product.sql (is_product_code AND
        # (valid sale OR cancellation)), so these counts match n_descriptions and
        # the chosen description. The ORDER BY matches the ranking in sql/03.
        for desc, valid_n, all_n in con.execute("""
            SELECT description,
                   COUNT(*) FILTER (WHERE is_valid_sale_line),
                   COUNT(*)
            FROM silver_transactions
            WHERE stock_code = ? AND description IS NOT NULL
              AND is_product_code
              AND (is_valid_sale_line OR invoice_type = 'cancellation')
            GROUP BY description
            ORDER BY 2 DESC, 3 DESC, description
        """, [code]).fetchall():
            mark = "*" if desc == chosen else " "
            print(f"   {mark} {desc:<45} valid={valid_n:<6,} all={all_n:,}")
finally:
    # Runs whether the checks passed or an assert failed
    con.close()
