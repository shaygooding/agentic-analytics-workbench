"""
04_check_case_codes.py
Reproduced on today's silver: 170 code pairs on raw codes (TRIM only, case
kept) over dim-scope lines (is_product_code AND (valid sale OR cancellation));
172 on sale or cancellation product lines; 173 on all silver lines. The scope
of the original analysis/04 run is not recorded.
Before sql/01 upper-cased stock codes, codes differed only by upper/lower case
(e.g. 85123A vs 85123a). analysis/04 groups UPPER(product_key) in dim_product,
so it prints 0 today because silver now upper-cases stock_code.
It is kept as the record of the check: are the case-only codes the same
product or different ones? It compares the chosen descriptions within each group.
Run from the project folder: python analysis/04_check_case_codes.py
"""
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"
con = duckdb.connect(str(DB_PATH), read_only=True)

# Every code that belongs to a case-only group, with its group key
# (the upper-cased code) and how many codes share the same description
con.execute("""
    CREATE TEMP TABLE case_groups AS
    SELECT
        UPPER(product_key) AS group_key,
        product_key,
        description,
        valid_sale_lines
    FROM dim_product
    WHERE UPPER(product_key) IN (
        SELECT UPPER(product_key) FROM dim_product
        GROUP BY UPPER(product_key) HAVING COUNT(*) > 1
    )
""")

# Summary: in how many groups do all codes share one description?
same, differ = con.execute("""
    SELECT
        COUNT(*) FILTER (WHERE n_desc = 1) AS same_description,
        COUNT(*) FILTER (WHERE n_desc > 1) AS different_description
    FROM (
        SELECT group_key, COUNT(DISTINCT UPPER(TRIM(description))) AS n_desc
        FROM case_groups GROUP BY group_key
    ) t
""").fetchone()
print(f"Groups where all codes share one description: {same:,}")
print(f"Groups where descriptions differ:             {differ:,}")

# What do the case patterns look like? (e.g. is it always a trailing letter?)
print("\nExamples (10 groups, codes with descriptions and valid lines):")
for (group_key,) in con.execute("""
    SELECT DISTINCT group_key FROM case_groups ORDER BY group_key LIMIT 10
""").fetchall():
    print(f"\n  {group_key}")
    for code, desc, n in con.execute("""
        SELECT product_key, description, valid_sale_lines
        FROM case_groups WHERE group_key = ? ORDER BY product_key
    """, [group_key]).fetchall():
        print(f"    {code:<12}{desc:<42}valid={n:,}")

# The groups where descriptions DIFFER, so we can judge them
print("\nGroups with DIFFERENT descriptions (up to 15):")
for (group_key,) in con.execute("""
    SELECT group_key FROM case_groups
    GROUP BY group_key
    HAVING COUNT(DISTINCT UPPER(TRIM(description))) > 1
    ORDER BY group_key LIMIT 15
""").fetchall():
    print(f"\n  {group_key}")
    for code, desc, n in con.execute("""
        SELECT product_key, description, valid_sale_lines
        FROM case_groups WHERE group_key = ? ORDER BY product_key
    """, [group_key]).fetchall():
        print(f"    {code:<12}{desc:<42}valid={n:,}")

con.close()