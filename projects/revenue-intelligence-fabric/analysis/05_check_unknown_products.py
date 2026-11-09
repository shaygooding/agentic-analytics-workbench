"""
05_check_unknown_products.py
Checks the product-code flag change behind docs/issues/001-unknown-product-codes.md.
The change is the uncommitted working-tree edit to sql/01_clean_transactions.sql:
UPPER on stock_code, and COALESCE on description inside is_product_code.
These checks were first run as read-only scratchpad queries by the reviewer.
This script saves them so the numbers can be re-run.

What it prints, in order:
  1. Line-level crosstab: old flag x new flag, with NULL-description counts.
  2. Distinct product codes flagged TRUE, old vs new (upper-cased key). Also the
     newly product codes: how many have no description, and the ones that have
     a description (the exceptions table).
     Section 3 is intentionally omitted so the numbers stay stable.
  4. The same counts on the raw key (stock_code_raw, TRIM only).
  5. Impact on lines whose OLD flag is NULL (price, customer, revenue, quantity).
     Also tests which counting basis gives the earlier 303 / 56 quantity split.
  6. Five example lines.
  7. Cross-check against dim_product 'Unknown description' rows (guarded).
  8. Described codes dropped by Option B, the count bridge, and code 22016.
  9. Description-variety share (metric-definitions section 7): headline on
     dim_product scope lines, and the raw-profile basis (23.0%).
 10. Before / after (issue 001): old flag vs new flag, revenue and scope counts.

Read-only: DuckDB is opened with read_only=True. This script creates no tables
or views. Every query uses CTEs.
Run from the project folder: py analysis/05_check_unknown_products.py
"""
from pathlib import Path

import duckdb
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"

# Read-only: this script only reads the database and never changes it
con = duckdb.connect(str(DB_PATH), read_only=True)


# Shared CTEs. These repeat the overlap, dedupe, and typing steps of
# sql/01_clean_transactions.sql, so the old and new flags can be built side by side.
# Steps 1 and 2 are the same in HEAD and in the working tree.
BASE_CTES = """
WITH
-- Step 1 (same as sql/01): sheet 1 owns dates before 2010-12-10, sheet 2 owns the rest.
overlap_resolved AS (
    SELECT *
    FROM bronze_online_retail
    WHERE (source_sheet = 'Year 2009-2010'
           AND CAST(InvoiceDate AS TIMESTAMP) <  TIMESTAMP '2010-12-10 00:00:00')
       OR (source_sheet = 'Year 2010-2011'
           AND CAST(InvoiceDate AS TIMESTAMP) >= TIMESTAMP '2010-12-10 00:00:00')
),
-- Step 2 (same as sql/01): drop exact duplicates on the 8 source columns, as raw text.
deduped AS (
    SELECT DISTINCT
        Invoice, StockCode, Description, Quantity,
        InvoiceDate, Price, "Customer ID", Country
    FROM overlap_resolved
),
-- Step 3: typing. Both code versions are kept so each flag can use its own:
--   stock_code_raw   = TRIM(StockCode)         (the HEAD stock_code, which was TRIM only)
--   stock_code_upper = UPPER(TRIM(StockCode))  (the working-tree stock_code)
-- HEAD line 34:    TRIM(StockCode)                        AS stock_code,
-- Working line 37: UPPER(TRIM(StockCode))                 AS stock_code,
-- Working line 38: TRIM(StockCode)                        AS stock_code_raw,
typed AS (
    SELECT
        TRIM(Invoice)                              AS invoice,
        TRIM(StockCode)                            AS stock_code_raw,
        UPPER(TRIM(StockCode))                     AS stock_code_upper,
        TRIM(Description)                          AS description,
        CAST(CAST(Quantity AS DOUBLE) AS INTEGER)  AS quantity,
        CAST(Price AS DOUBLE)                      AS price,
        TRY_CAST(TRY_CAST("Customer ID" AS DOUBLE) AS INTEGER) AS customer_id,
        CASE
            WHEN TRIM(Invoice) LIKE 'C%' THEN 'cancellation'
            WHEN TRIM(Invoice) LIKE 'A%' THEN 'bad_debt'
            ELSE 'sale'
        END                                        AS invoice_type
    FROM deduped
),
-- Step 4: the two product-code flags.
-- OLD flag = committed version. Quoted verbatim from:
--   git show HEAD:projects/revenue-intelligence-fabric/sql/01_clean_transactions.sql
--        (stock_code NOT IN ('POST', 'DOT', 'M', 'm', 'C2', 'D', 'S',
--                            'BANK CHARGES', 'ADJUST', 'AMAZONFEE',
--                            'PADS', 'CRUK', 'B', 'TEST001')
--         AND stock_code NOT LIKE 'gift_0001_%'
--         AND description NOT LIKE 'Dotcomgiftshop Gift Voucher%') AS is_product_code
-- In this script, HEAD's stock_code is stock_code_raw (same TRIM-only value).
--
-- NEW flag = working tree. Quoted verbatim from:
--   projects/revenue-intelligence-fabric/sql/01_clean_transactions.sql (working file)
--        (stock_code NOT IN ('POST', 'DOT', 'M', 'C2', 'D', 'S',
--                            'BANK CHARGES', 'ADJUST', 'AMAZONFEE',
--                            'PADS', 'CRUK', 'B', 'TEST001')
--         AND stock_code NOT LIKE 'GIFT_0001_%'
--         AND COALESCE(description, '') NOT LIKE 'Dotcomgiftshop Gift Voucher%') AS is_product_code
-- In this script, the working file's stock_code is stock_code_upper.
-- Only the column name is swapped. The logic text is the same.
flagged AS (
    SELECT
        *,
        (stock_code_raw NOT IN ('POST', 'DOT', 'M', 'm', 'C2', 'D', 'S',
                            'BANK CHARGES', 'ADJUST', 'AMAZONFEE',
                            'PADS', 'CRUK', 'B', 'TEST001')
         AND stock_code_raw NOT LIKE 'gift_0001_%'
         AND description NOT LIKE 'Dotcomgiftshop Gift Voucher%') AS old_ipc,
        (stock_code_upper NOT IN ('POST', 'DOT', 'M', 'C2', 'D', 'S',
                            'BANK CHARGES', 'ADJUST', 'AMAZONFEE',
                            'PADS', 'CRUK', 'B', 'TEST001')
         AND stock_code_upper NOT LIKE 'GIFT_0001_%'
         AND COALESCE(description, '') NOT LIKE 'Dotcomgiftshop Gift Voucher%') AS new_ipc
    FROM typed
)
"""


def show(title, frame):
    """Print a titled table. Whole numbers get thousands separators."""
    print(f"\n{title}")
    shown = frame.copy()
    for column in shown.columns:
        if pd.api.types.is_integer_dtype(shown[column]):
            shown[column] = shown[column].map(lambda value: f"{value:,}")
        elif pd.api.types.is_float_dtype(shown[column]):
            shown[column] = shown[column].map(lambda value: f"{value:,.2f}")
    print(shown.to_string(index=False))


def code_level_sql(key_column, line_filter="TRUE"):
    """
    One row per product code (key_column). For each code:
    whether ANY of its lines is flagged TRUE under old and under new, and how
    many of its lines have a description. A code can have several lines, so
    'any' means at least one line.
    """
    return f"""
    SELECT
        {key_column} AS code,
        COALESCE(BOOL_OR(old_ipc), FALSE) AS any_old_true,
        COALESCE(BOOL_OR(new_ipc), FALSE) AS any_new_true,
        COUNT(*) AS lines,
        COUNT(*) FILTER (WHERE description IS NOT NULL) AS lines_with_description
    FROM flagged
    WHERE {line_filter}
    GROUP BY 1
    """


# ---------------------------------------------------------------------------
# Section 1: line-level crosstab, old flag x new flag
# ---------------------------------------------------------------------------
print("=" * 78)
print("1. LINE-LEVEL CROSSTAB: OLD flag x NEW flag (all lines in the rebuilt silver)")
print("=" * 78)

# Row count check: the rebuilt lines should match silver_transactions exactly
silver_rows = con.execute("SELECT COUNT(*) FROM silver_transactions").fetchone()[0]
rebuilt_rows = con.execute(BASE_CTES + "SELECT COUNT(*) FROM flagged").fetchone()[0]
print(f"Rows in silver_transactions: {silver_rows:,}")
print(f"Rows rebuilt here:           {rebuilt_rows:,}   match: {silver_rows == rebuilt_rows}")

# Crosstab. NULL is written out as text so it shows up as its own row.
crosstab_sql = BASE_CTES + """
SELECT
    CASE WHEN old_ipc IS NULL THEN 'NULL' WHEN old_ipc THEN 'TRUE' ELSE 'FALSE' END AS old_ipc,
    CASE WHEN new_ipc IS NULL THEN 'NULL' WHEN new_ipc THEN 'TRUE' ELSE 'FALSE' END AS new_ipc,
    COUNT(*) AS lines,
    COUNT(*) FILTER (WHERE description IS NULL) AS lines_null_description
FROM flagged
GROUP BY 1, 2
ORDER BY 1, 2
"""
show("Crosstab (count of lines, and count of lines with NULL description):",
     con.execute(crosstab_sql).df())

# Cross-check: rebuilt NEW TRUE count should equal the silver table's own flag
silver_true = con.execute(
    "SELECT COUNT(*) FROM silver_transactions WHERE is_product_code"
).fetchone()[0]
new_true = con.execute(BASE_CTES + "SELECT COUNT(*) FROM flagged WHERE new_ipc").fetchone()[0]
print(f"\nNEW TRUE lines here: {new_true:,}   silver is_product_code TRUE: {silver_true:,}"
      f"   match: {new_true == silver_true}")


# ---------------------------------------------------------------------------
# Sections 2-4: distinct product codes, old vs new, on two keys
# ---------------------------------------------------------------------------
def code_count_table(key_column, key_label):
    """Count codes flagged TRUE old vs new, and the newly-product codes."""
    # Each code is one group, keyed on key_column. The flags are rolled up
    # with BOOL_OR, so a code is 'TRUE' if any of its lines is TRUE.
    sql = BASE_CTES + ", code_level AS (" + code_level_sql(key_column) + """)
    SELECT
        COUNT(*) FILTER (WHERE any_old_true)                          AS codes_true_old,
        COUNT(*) FILTER (WHERE any_new_true)                          AS codes_true_new,
        COUNT(*) FILTER (WHERE any_new_true) - COUNT(*) FILTER (WHERE any_old_true)
                                                                       AS difference_new_minus_old,
        COUNT(*) FILTER (WHERE any_new_true AND NOT any_old_true)     AS newly_product_codes,
        COUNT(*) FILTER (WHERE any_old_true AND NOT any_new_true)     AS codes_dropped,
        COUNT(*) FILTER (WHERE any_new_true AND NOT any_old_true
                         AND lines_with_description = 0)              AS newly_only_on_null_description,
        COUNT(*) FILTER (WHERE any_new_true AND NOT any_old_true
                         AND lines_with_description > 0)              AS newly_with_a_description_exception
    FROM code_level
    """
    # One result row with one number per metric. Turn it into a metric/value table.
    # The labels below are in the same order as the SELECT columns above.
    metric_labels = [
        "Codes flagged TRUE, old",
        "Codes flagged TRUE, new",
        "Difference (new minus old)",
        "Newly product codes (TRUE new, not TRUE old)",
        "Codes dropped (TRUE old, not TRUE new)",
        "  ...of which only on NULL-description lines",
        "  ...exceptions (have a description on some line)",
    ]
    result_row = con.execute(sql).fetchone()
    return pd.DataFrame({
        "metric": metric_labels,
        key_label: [int(value) for value in result_row],
    })


# Section 2: upper-cased key (the key the working-tree silver uses)
print("\n" + "=" * 78)
print("2. DISTINCT PRODUCT CODES FLAGGED TRUE: OLD vs NEW (key = UPPER(TRIM(StockCode)))")
print("=" * 78)
show("Codes (upper-cased key):", code_count_table("stock_code_upper", "upper_key"))

# Exceptions: newly product codes that have a description on at least one line
exceptions_sql = BASE_CTES + ", code_level AS (" + code_level_sql("stock_code_upper") + """)
    SELECT
        f.stock_code_upper,
        f.stock_code_raw,
        f.invoice,
        f.description,
        f.quantity,
        f.price,
        f.customer_id,
        f.invoice_type,
        f.old_ipc,
        f.new_ipc
    FROM flagged f
    JOIN code_level c ON f.stock_code_upper = c.code
    WHERE c.any_new_true AND NOT c.any_old_true AND c.lines_with_description > 0
    ORDER BY f.stock_code_upper, f.invoice
"""
show("Exceptions: newly product codes with a description on at least one line "
     "(all lines of each such code):",
     con.execute(exceptions_sql).df())


# Section 3 is intentionally omitted. The section numbers are kept stable because
# docs and issue 001 cite them by number, so renumbering would break those references.
# The newly-product code list is printed under section 2 (as the exceptions table).
# Sections 1, 2, 4, 5 to 10 keep the numbers they have always had.
# ---------------------------------------------------------------------------
# Section 4: same counts on the raw key (TRIM only, before upper-casing)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("4. SAME COUNTS ON THE RAW KEY (key = stock_code_raw = TRIM(StockCode))")
print("=" * 78)
show("Codes (raw key):", code_count_table("stock_code_raw", "raw_key"))


# ---------------------------------------------------------------------------
# Section 5: impact on lines whose OLD flag is NULL
# ---------------------------------------------------------------------------
# NULL_LINES_CTE is the set of lines the committed version left out of the
# product flag (old flag NULL). The working-tree fix moves these lines to TRUE.
NULL_LINES_CTE = ", null_lines AS (SELECT * FROM flagged WHERE old_ipc IS NULL)"

print("\n" + "=" * 78)
print("5. IMPACT ON LINES WHOSE OLD FLAG IS NULL")
print("=" * 78)

# Size and money on these lines. 'Valid' uses the NEW flag, like is_valid_sale_line.
impact_sql = BASE_CTES + NULL_LINES_CTE + """
    SELECT
        COUNT(*)                                     AS lines,
        COUNT(*) FILTER (WHERE price > 0)            AS lines_price_above_0,
        COUNT(customer_id)                           AS lines_with_customer_id,
        COUNT(*) FILTER (WHERE invoice_type = 'sale'
                         AND new_ipc
                         AND quantity > 0
                         AND price > 0)              AS valid_sale_lines_new_flag,
        SUM(quantity * price)                        AS sum_line_amount
    FROM null_lines
"""
show("Old-NULL lines: size and money (lines, not codes):", con.execute(impact_sql).df())

# Which invoice types these lines belong to
invoice_type_sql = BASE_CTES + NULL_LINES_CTE + """
    SELECT invoice_type, COUNT(*) AS lines
    FROM null_lines
    GROUP BY invoice_type
    ORDER BY invoice_type
"""
show("Old-NULL lines by invoice_type (lines):", con.execute(invoice_type_sql).df())

# Quantity profile on LINES. Each line counts once, whatever its code.
quantity_lines_sql = BASE_CTES + NULL_LINES_CTE + """
    SELECT
        COUNT(*) FILTER (WHERE quantity < 0)  AS lines_qty_below_0,
        COUNT(*) FILTER (WHERE quantity = 0)  AS lines_qty_equal_0,
        COUNT(*) FILTER (WHERE quantity > 0)  AS lines_qty_above_0,
        MIN(quantity)                         AS qty_min,
        MEDIAN(quantity)                      AS qty_median,
        MAX(quantity)                         AS qty_max
    FROM null_lines
"""
show("QUANTITY PROFILE, LINES (old-NULL lines):", con.execute(quantity_lines_sql).df())

# The earlier report said "303 with quantity <= 0 and 56 with quantity > 0"
# with no stated basis. Here are the candidate bases, side by side.
# Each row splits one group into quantity <= 0 and quantity > 0.
# A code's quantity test uses its max quantity, so 'max <= 0' means no line of it is positive.
candidates_sql = BASE_CTES + NULL_LINES_CTE + """
    , null_codes_upper AS (
        SELECT stock_code_upper AS code, MAX(quantity) AS max_qty
        FROM null_lines GROUP BY 1
    ),
    null_codes_raw AS (
        SELECT stock_code_raw AS code, MAX(quantity) AS max_qty
        FROM null_lines GROUP BY 1
    ),
    code_max_all_lines AS (
        SELECT stock_code_upper AS code, MAX(quantity) AS max_qty
        FROM flagged GROUP BY 1
    ),
    newly_codes AS (
        SELECT c.code
        FROM (""" + code_level_sql("stock_code_upper") + """) c
        WHERE c.any_new_true AND NOT c.any_old_true
    )
    SELECT
        'Lines, old-NULL' AS basis,
        COUNT(*) FILTER (WHERE quantity <= 0) AS le_0,
        COUNT(*) FILTER (WHERE quantity > 0) AS gt_0,
        COUNT(*) AS total
    FROM null_lines
    UNION ALL
    SELECT
        'Codes (upper), old-NULL lines, max qty',
        COUNT(*) FILTER (WHERE max_qty <= 0),
        COUNT(*) FILTER (WHERE max_qty > 0),
        COUNT(*)
    FROM null_codes_upper
    UNION ALL
    SELECT
        'Codes (raw), old-NULL lines, max qty',
        COUNT(*) FILTER (WHERE max_qty <= 0),
        COUNT(*) FILTER (WHERE max_qty > 0),
        COUNT(*)
    FROM null_codes_raw
    UNION ALL
    SELECT
        'Newly product codes (upper), max qty over ALL their lines',
        COUNT(*) FILTER (WHERE m.max_qty <= 0),
        COUNT(*) FILTER (WHERE m.max_qty > 0),
        COUNT(*)
    FROM newly_codes n
    JOIN code_max_all_lines m ON n.code = m.code
"""
show("Candidate bases for the earlier 303 / 56 split (quantity <= 0 vs > 0):",
     con.execute(candidates_sql).df())


# Per-code view, labelled as CODES (not lines): how many codes have at least one
# old-NULL line with quantity > 0, and how many are all <= 0 on those lines.
per_code_sql = BASE_CTES + NULL_LINES_CTE + """
    , null_codes_upper AS (
        SELECT
            stock_code_upper AS code,
            COUNT(*) FILTER (WHERE quantity > 0) AS lines_qty_above_0,
            COUNT(*) FILTER (WHERE quantity <= 0) AS lines_qty_le_0
        FROM null_lines GROUP BY 1
    )
    SELECT
        COUNT(*) FILTER (WHERE lines_qty_above_0 > 0)  AS codes_with_any_qty_above_0,
        COUNT(*) FILTER (WHERE lines_qty_above_0 = 0)  AS codes_all_qty_le_0,
        COUNT(*)                                       AS codes_total
    FROM null_codes_upper
"""
show("PER-CODE QUANTITY SPLIT (codes, not lines; upper key, old-NULL lines):",
     con.execute(per_code_sql).df())


# ---------------------------------------------------------------------------
# Section 6: five example lines
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("6. FIVE EXAMPLE LINES (old-NULL lines, ordered by raw stock code)")
print("=" * 78)
examples_sql = BASE_CTES + NULL_LINES_CTE + """
    SELECT
        stock_code_raw,
        description,
        quantity,
        price,
        customer_id,
        invoice_type
    FROM null_lines
    ORDER BY stock_code_raw, invoice
    LIMIT 5
"""
show("Example lines:", con.execute(examples_sql).df())


# ---------------------------------------------------------------------------
# Section 7: cross-check against dim_product (separate and guarded)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("7. CROSS-CHECK: NEWLY PRODUCT CODES vs dim_product 'Unknown description' ROWS")
print("=" * 78)


def run_dim_product_check():
    """
    Compare the newly product codes with the Unknown rows in dim_product.
    What the 'newly' set is (the query below; this is NOT the sql/03 filter):
      - Lines: invoice_type IN ('sale', 'cancellation') only. There is no
        valid-sale test (price and quantity are not checked here). The product
        test is the new flag (new_ipc) inside any_new_true.
      - A code is 'newly' if at least one of its lines has new_ipc TRUE and no
        line in that set has old_ipc TRUE.
    sql/03_dim_product.sql keeps valid sale OR cancellation lines with
    is_product_code TRUE, so the two sets can differ. For example, a code seen
    only on zero-price sale lines would be 'newly' here but not in dim_product.
    Expected after the Option B rebuild (dim_product 4,739 rows; see
    docs/issues/001-unknown-product-codes.md): 0 Unknown rows, in_both 0,
    newly_product_not_unknown 352, unknown_not_newly_product 0.
    The Unknown count is printed so that can be seen directly.
    """
    # Guard 1: stop cleanly if dim_product has not been built yet
    dim_found = con.execute("""
        SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'dim_product'
    """).fetchone()[0]
    if dim_found == 0:
        print("dim_product not found; cross-check skipped.")
        return

    # Guard 2: stop cleanly if dim_product has a different shape than expected
    try:
        dim_summary = con.execute("""
            SELECT
                COUNT(*) AS dim_rows,
                COUNT(*) FILTER (WHERE description = 'Unknown description') AS unknown_description_rows
            FROM dim_product
        """).df()
        show("dim_product rows:", dim_summary)

        # Newly product codes on all sale and cancellation lines (no valid-sale
        # test; see the docstring), upper-cased key. sql/03 is narrower.
        dim_check = con.execute(BASE_CTES + ", code_level_dim AS ("
                                + code_level_sql("stock_code_upper",
                                                 "invoice_type IN ('sale', 'cancellation')")
                                + """),
            newly AS (
                SELECT code FROM code_level_dim
                WHERE any_new_true AND NOT any_old_true
            ),
            unknown AS (
                SELECT product_key AS code
                FROM dim_product
                WHERE description = 'Unknown description'
            )
            SELECT
                COUNT(*) FILTER (WHERE n.code IS NOT NULL AND u.code IS NOT NULL) AS in_both,
                COUNT(*) FILTER (WHERE n.code IS NOT NULL AND u.code IS NULL)     AS newly_product_not_unknown,
                COUNT(*) FILTER (WHERE n.code IS NULL AND u.code IS NOT NULL)     AS unknown_not_newly_product
            FROM newly n
            FULL OUTER JOIN unknown u ON n.code = u.code
        """).df()
        show("Newly product codes vs Unknown description rows:", dim_check)
    except duckdb.Error as error:
        print(f"dim_product check could not run: {error}")


run_dim_product_check()


# ---------------------------------------------------------------------------
# Shared helpers for sections 8-10
# ---------------------------------------------------------------------------
def one_row_dict(sql):
    """Run a query that returns one row. Give back {column name: Python value}."""
    cursor = con.execute(sql)
    names = [column[0] for column in cursor.description]
    return dict(zip(names, cursor.fetchone()))


def fmt(value):
    """Format one value for a metric table: commas for whole numbers, 2 dp for money."""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return "n/a" if value is None else str(value)


def show_metric_rows(title, labels, values):
    """Print a metric / value table from two lists of the same length."""
    show(title, pd.DataFrame({"metric": labels, "value": [fmt(v) for v in values]}))


def show_before_after(title, labels, before_values, after_values):
    """Print a metric table with a 'before' and an 'after' column (same length lists)."""
    show(title, pd.DataFrame({
        "metric": labels,
        "before (HEAD flag)": [fmt(v) for v in before_values],
        "after (working-tree flag)": [fmt(v) for v in after_values],
    }))


def current_dim_rows():
    """Row count of dim_product as it is in the database now, or None if not built."""
    found = con.execute(
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'dim_product'"
    ).fetchone()[0]
    if found == 0:
        return None
    return con.execute("SELECT COUNT(*) FROM dim_product").fetchone()[0]


# Line sets and code sets for sections 8 and 9. They are CTEs that go after BASE_CTES.
#   old_scope_lines = sale or cancellation lines with is_product_code TRUE (NEW flag).
#                     This is what dim_product holds today (5,109 codes).
#   new_scope_lines = Option B: valid sale lines OR cancellation lines, with
#                     is_product_code TRUE. This is the rule in sql/03_dim_product.sql.
# Option B only removes codes, so every code in new_scope is also in old_scope.
SCOPE_CTES = """
, old_scope_lines AS (
    SELECT * FROM flagged
    WHERE new_ipc AND invoice_type IN ('sale', 'cancellation')
),
new_scope_lines AS (
    SELECT * FROM flagged
    WHERE new_ipc
      AND (invoice_type = 'cancellation'
           OR (invoice_type = 'sale' AND quantity > 0 AND price > 0))
),
-- Distinct codes in each line set (upper-cased key, as in section 2)
old_scope_codes AS (SELECT DISTINCT stock_code_upper AS code FROM old_scope_lines),
new_scope_codes AS (SELECT DISTINCT stock_code_upper AS code FROM new_scope_lines),
-- The 352 newly-product codes, with the same definition as section 2 (all lines)
code_level AS (""" + code_level_sql("stock_code_upper") + """),
newly_codes AS (
    SELECT code FROM code_level
    WHERE any_new_true AND NOT any_old_true
),
-- Codes in the old scope that Option B drops, and that are NOT in the 352 set
dropped_codes AS (
    SELECT o.code
    FROM old_scope_codes o
    WHERE NOT EXISTS (SELECT 1 FROM new_scope_codes n WHERE n.code = o.code)
      AND NOT EXISTS (SELECT 1 FROM newly_codes w WHERE w.code = o.code)
),
-- ...those with at least one non-NULL description on an old-scope line
described_dropped_codes AS (
    SELECT d.code
    FROM dropped_codes d
    WHERE EXISTS (
        SELECT 1 FROM old_scope_lines l
        WHERE l.stock_code_upper = d.code AND l.description IS NOT NULL
    )
),
-- ...and the rest, with no description on any old-scope line (expected 0)
undescribed_dropped_codes AS (
    SELECT d.code
    FROM dropped_codes d
    WHERE NOT EXISTS (
        SELECT 1 FROM old_scope_lines l
        WHERE l.stock_code_upper = d.code AND l.description IS NOT NULL
    )
)
"""


# ---------------------------------------------------------------------------
# Section 8: described codes dropped by Option B, and the count bridge
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("8. DESCRIBED CODES DROPPED BY OPTION B, AND THE COUNT BRIDGE")
print("=" * 78)

# 8a. Bridge: old scope, minus the 352 newly-product codes, minus the described
# dropped codes, should equal the Option B scope. The subtraction is done in SQL.
bridge_sql = BASE_CTES + SCOPE_CTES + """
, counts AS (
    SELECT
        (SELECT COUNT(*) FROM old_scope_codes) AS old_scope,
        (SELECT COUNT(*) FROM old_scope_codes o
          WHERE EXISTS (SELECT 1 FROM newly_codes w WHERE w.code = o.code)) AS newly_in_old_scope,
        (SELECT COUNT(*) FROM described_dropped_codes) AS described_dropped,
        (SELECT COUNT(*) FROM undescribed_dropped_codes) AS undescribed_dropped,
        (SELECT COUNT(*) FROM new_scope_codes) AS new_scope,
        (SELECT COUNT(*) FROM newly_codes) AS newly_total,
        (SELECT COUNT(*) FROM newly_codes w
          WHERE EXISTS (SELECT 1 FROM new_scope_codes n WHERE n.code = w.code)) AS newly_still_in_new_scope
)
SELECT
    *,
    old_scope - newly_in_old_scope - described_dropped AS bridge_result
FROM counts
"""
bridge = one_row_dict(bridge_sql)
dim_rows_now = current_dim_rows()
show_metric_rows(
    "8a. Bridge (distinct codes):",
    [
        "Old scope: sale or cancellation lines, is_product_code (dim_product rule before Option B)",
        "minus: newly-product codes in old scope (the 352, section 2 set)",
        "minus: described codes dropped by Option B",
        "= bridge result",
        "Option B scope: valid sale or cancellation lines, is_product_code",
        "Bridge result equals Option B scope",
        "dim_product rows now in the database (after the rebuild)",
        "dim_product rows equal Option B scope",
        "Check: 352 set size (section 2 definition)",
        "Check: newly-product codes still in Option B scope (expected 0)",
        "Check: dropped codes with no description (expected 0)",
    ],
    [
        bridge["old_scope"],
        bridge["newly_in_old_scope"],
        bridge["described_dropped"],
        bridge["bridge_result"],
        bridge["new_scope"],
        bridge["bridge_result"] == bridge["new_scope"],
        "not built" if dim_rows_now is None else dim_rows_now,
        "n/a" if dim_rows_now is None else dim_rows_now == bridge["new_scope"],
        bridge["newly_total"],
        bridge["newly_still_in_new_scope"],
        bridge["undescribed_dropped"],
    ],
)

# 8b. Code 22016 (named in docs/silver-reconciliation.md): its lines and its set membership.
code_22016_lines_sql = BASE_CTES + """
SELECT
    COUNT(*)                                                       AS lines,
    COUNT(*) FILTER (WHERE description IS NULL)                    AS lines_null_description,
    COUNT(*) FILTER (WHERE price = 0)                              AS lines_price_0,
    COUNT(*) FILTER (WHERE invoice_type = 'sale' AND new_ipc
                     AND quantity > 0 AND price > 0)               AS valid_sale_lines,
    COUNT(*) FILTER (WHERE invoice_type = 'cancellation' AND new_ipc) AS product_cancellation_lines
FROM flagged
WHERE stock_code_upper = '22016'
"""
code_22016_sets_sql = BASE_CTES + SCOPE_CTES + """
SELECT
    EXISTS (SELECT 1 FROM newly_codes WHERE code = '22016')       AS in_newly_product_352,
    EXISTS (SELECT 1 FROM old_scope_codes WHERE code = '22016')   AS in_old_scope,
    EXISTS (SELECT 1 FROM new_scope_codes WHERE code = '22016')   AS in_option_b_scope
"""
line_22016 = one_row_dict(code_22016_lines_sql)
sets_22016 = one_row_dict(code_22016_sets_sql)
show_metric_rows(
    "8b. Code 22016 (lines use the NEW flag):",
    [
        "Lines (all invoice types)",
        "Lines with NULL description",
        "Lines with price 0",
        "Valid sale lines",
        "Product cancellation lines",
        "In the 352 newly-product set",
        "In the old scope (dim_product before Option B)",
        "In the Option B scope (dim_product after Option B)",
    ],
    [
        line_22016["lines"],
        line_22016["lines_null_description"],
        line_22016["lines_price_0"],
        line_22016["valid_sale_lines"],
        line_22016["product_cancellation_lines"],
        sets_22016["in_newly_product_352"],
        sets_22016["in_old_scope"],
        sets_22016["in_option_b_scope"],
    ],
)

# 8c. The 'described' codes dropped by Option B, one row per code.
# Lines = old-scope lines (NEW flag, sale or cancellation). Most common description
# = most lines, then alphabetical, the same tie-break as sql/03_dim_product.sql.
dropped_code_stats_sql = BASE_CTES + SCOPE_CTES + """
, per_code_stats AS (
    SELECT
        l.stock_code_upper                                                AS code,
        COUNT(DISTINCT l.description)                                     AS distinct_descriptions,
        COUNT(*)                                                          AS lines,
        MIN(l.quantity)                                                   AS min_quantity,
        MAX(l.quantity)                                                   AS max_quantity,
        MAX(l.price)                                                      AS max_price,
        COUNT(l.customer_id)                                              AS lines_with_customer_id,
        COUNT(*) FILTER (WHERE l.invoice_type = 'sale'
                         AND l.quantity > 0 AND l.price > 0)              AS valid_sale_lines,
        COUNT(*) FILTER (WHERE l.invoice_type = 'cancellation')           AS product_cancellation_lines
    FROM old_scope_lines l
    JOIN described_dropped_codes d ON d.code = l.stock_code_upper
    GROUP BY 1
),
description_lines AS (
    SELECT
        l.stock_code_upper AS code,
        l.description,
        COUNT(*) AS description_lines
    FROM old_scope_lines l
    JOIN described_dropped_codes d ON d.code = l.stock_code_upper
    WHERE l.description IS NOT NULL
    GROUP BY 1, 2
),
top_description AS (
    SELECT
        code,
        description,
        description_lines,
        ROW_NUMBER() OVER (PARTITION BY code
                           ORDER BY description_lines DESC, description) AS rn
    FROM description_lines
)
SELECT
    p.code,
    t.description        AS most_common_description,
    t.description_lines  AS most_common_lines,
    p.distinct_descriptions,
    p.lines,
    p.min_quantity,
    p.max_quantity,
    p.max_price,
    p.lines_with_customer_id,
    p.valid_sale_lines,
    p.product_cancellation_lines
FROM per_code_stats p
LEFT JOIN top_description t ON t.code = p.code AND t.rn = 1
ORDER BY p.code
"""
dropped_code_stats = con.execute(dropped_code_stats_sql).df()
show("8c. Described codes dropped by Option B (one row per code):", dropped_code_stats)
print(f"Codes listed: {len(dropped_code_stats):,}   (expected 18)")


# ---------------------------------------------------------------------------
# Section 9: description-variety share (metric-definitions section 7)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("9. DESCRIPTION-VARIETY SHARE (metric-definitions section 7)")
print("=" * 78)

# 9i. Headline. Basis: dim_product scope lines (Option B). Denominator = distinct codes
# on those lines. Numerator = codes with 2 or more distinct non-NULL descriptions.
headline_sql = BASE_CTES + SCOPE_CTES + """
, headline_codes AS (
    SELECT
        stock_code_upper AS code,
        COUNT(DISTINCT description) AS n_descriptions
    FROM new_scope_lines
    GROUP BY 1
)
SELECT
    COUNT(*)                                       AS codes,
    COUNT(*) FILTER (WHERE n_descriptions >= 2)    AS codes_with_2_plus_descriptions
FROM headline_codes
"""
headline = one_row_dict(headline_sql)
headline_share = headline["codes_with_2_plus_descriptions"] / headline["codes"]
show_metric_rows(
    "9i. HEADLINE. Basis: dim_product scope lines (valid sale OR cancellation, "
    "is_product_code TRUE; NEW flag). Codes with 2+ distinct non-NULL descriptions:",
    [
        "Numerator: codes with 2+ distinct non-NULL descriptions",
        "Denominator: distinct codes on dim_product scope lines",
        "Share",
    ],
    [
        headline["codes_with_2_plus_descriptions"],
        headline["codes"],
        f"{headline_share:.1%}",
    ],
)

# 9ii. Raw-profile basis, the same as analysis/00_profile_raw.py section 8. Basis:
#   - source: bronze_online_retail, both sheets stacked, no overlap or duplicate
#     removal (the same as the raw Excel the profile read)
#   - codes: StockCode trimmed (raw key, NOT upper-cased), kept when they match
#     ^\d{5} (5 digits at the start, as profile section 7 does)
#   - descriptions: trimmed; NULL is not a description (pandas nunique skips NaN)
#   - line types: all of them (sale, cancellation, bad debt)
# A raw string is used so the regex backslash reaches DuckDB unchanged.
raw_basis_sql = r"""
WITH
raw_product_lines AS (
    SELECT TRIM(StockCode) AS stock_code_raw, TRIM(Description) AS description
    FROM bronze_online_retail
    WHERE regexp_matches(TRIM(StockCode), '^\d{5}')
),
raw_codes AS (
    SELECT
        stock_code_raw,
        COUNT(DISTINCT description) AS n_descriptions,
        COUNT(*)                    AS lines
    FROM raw_product_lines
    GROUP BY 1
)
SELECT
    COUNT(*)                                     AS codes,
    COUNT(*) FILTER (WHERE n_descriptions >= 2)  AS codes_with_2_plus_descriptions,
    SUM(lines)                                   AS product_coded_lines
FROM raw_codes
"""
raw_basis = one_row_dict(raw_basis_sql)
raw_share = raw_basis["codes_with_2_plus_descriptions"] / raw_basis["codes"]
raw_basis_text = ("bronze_online_retail, all rows (both sheets, no dedupe); "
                  "raw key TRIM(StockCode) matching ^\\d{5}; TRIM(Description), "
                  "NULL not counted; all line types")
print(f"\nRaw-profile basis: {raw_basis_text}")
show_metric_rows(
    "9ii. ALL RAW LINES (profile basis, analysis/00_profile_raw.py section 8):",
    [
        "Numerator: codes with 2+ distinct non-NULL descriptions",
        "Denominator: distinct raw product codes",
        "Product-coded lines in the basis (context)",
        "Share",
        "Check: profile figure, 1,207 of 5,242 (docs/data-profile-raw.md) reproduced",
    ],
    [
        raw_basis["codes_with_2_plus_descriptions"],
        raw_basis["codes"],
        raw_basis["product_coded_lines"],
        f"{raw_share:.1%}",
        (raw_basis["codes_with_2_plus_descriptions"] == 1207 and raw_basis["codes"] == 5242),
    ],
)


# ---------------------------------------------------------------------------
# Section 10: before / after for issue 001 (OLD flag vs NEW flag)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("10. BEFORE / AFTER (issue 001): OLD flag (HEAD) vs NEW flag (working tree)")
print("=" * 78)

# 10a. Revenue and line counts. Before = old flag, after = new flag (BASE_CTES).
# Gross = sum of line_amount on valid sale lines. Cancelled = sum of |line_amount|
# on product cancellation lines. Net = gross minus cancelled (metric-definitions section 2).
money_sql = BASE_CTES + """
, measures AS (
    SELECT
        COUNT(*) FILTER (WHERE invoice_type = 'sale' AND old_ipc
                         AND quantity > 0 AND price > 0)                     AS valid_sale_lines_before,
        COUNT(*) FILTER (WHERE invoice_type = 'sale' AND new_ipc
                         AND quantity > 0 AND price > 0)                     AS valid_sale_lines_after,
        COUNT(*) FILTER (WHERE invoice_type = 'cancellation' AND old_ipc)    AS product_cancel_lines_before,
        COUNT(*) FILTER (WHERE invoice_type = 'cancellation' AND new_ipc)    AS product_cancel_lines_after,
        COALESCE(SUM(quantity * price) FILTER (WHERE invoice_type = 'sale' AND old_ipc
                         AND quantity > 0 AND price > 0), 0)                 AS gross_before,
        COALESCE(SUM(quantity * price) FILTER (WHERE invoice_type = 'sale' AND new_ipc
                         AND quantity > 0 AND price > 0), 0)                 AS gross_after,
        COALESCE(SUM(ABS(quantity * price)) FILTER (WHERE invoice_type = 'cancellation'
                         AND old_ipc), 0)                                    AS cancelled_before,
        COALESCE(SUM(ABS(quantity * price)) FILTER (WHERE invoice_type = 'cancellation'
                         AND new_ipc), 0)                                    AS cancelled_after
    FROM flagged
)
SELECT
    m.*,
    m.gross_before - m.cancelled_before AS net_before,
    m.gross_after - m.cancelled_after   AS net_after
FROM measures m
"""
money = one_row_dict(money_sql)

# Cross-check: the rebuilt new-flag numbers should match the silver table itself.
silver_check_sql = """
SELECT
    COUNT(*) FILTER (WHERE is_valid_sale_line)                                   AS valid_sale_lines,
    COUNT(*) FILTER (WHERE invoice_type = 'cancellation' AND is_product_code)    AS product_cancel_lines,
    COALESCE(SUM(line_amount) FILTER (WHERE is_valid_sale_line), 0)              AS gross,
    COALESCE(SUM(ABS(line_amount)) FILTER (WHERE invoice_type = 'cancellation'
                                           AND is_product_code), 0)              AS cancelled
FROM silver_transactions
"""
silver = one_row_dict(silver_check_sql)
show_before_after(
    "10a. Revenue and lines (before = OLD flag, after = NEW flag):",
    [
        "Valid sale lines (count)",
        "Product cancellation lines (count)",
        "Gross revenue, valid sale lines (GBP)",
        "Cancelled revenue, product cancellation lines (GBP)",
        "Net revenue = gross minus cancelled (GBP)",
    ],
    [
        money["valid_sale_lines_before"],
        money["product_cancel_lines_before"],
        money["gross_before"],
        money["cancelled_before"],
        money["net_before"],
    ],
    [
        money["valid_sale_lines_after"],
        money["product_cancel_lines_after"],
        money["gross_after"],
        money["cancelled_after"],
        money["net_after"],
    ],
)
print(f"\nSilver check, after (silver_transactions): valid sale lines {silver['valid_sale_lines']:,}, "
      f"product cancellation lines {silver['product_cancel_lines']:,}, "
      f"gross {silver['gross']:,.2f}, cancelled {silver['cancelled']:,.2f}")
print(f"Matches the rebuilt new-flag numbers: "
      f"{silver['valid_sale_lines'] == money['valid_sale_lines_after']} (sale lines), "
      f"{silver['product_cancel_lines'] == money['product_cancel_lines_after']} (cancellation lines), "
      f"{abs(silver['gross'] - money['gross_after']) < 0.005} (gross), "
      f"{abs(silver['cancelled'] - money['cancelled_after']) < 0.005} (cancelled)")

# 10b. Product-code scope counts (distinct upper-cased codes), before and after.
# 'Sale or cancellation' is the pre-Option-B dim rule. 'Option B' is the new rule.
scope_sql = BASE_CTES + """
SELECT
    COUNT(DISTINCT stock_code_upper) FILTER (WHERE old_ipc
        AND invoice_type IN ('sale', 'cancellation'))                           AS pre_b_before,
    COUNT(DISTINCT stock_code_upper) FILTER (WHERE new_ipc
        AND invoice_type IN ('sale', 'cancellation'))                           AS pre_b_after,
    COUNT(DISTINCT stock_code_upper) FILTER (WHERE old_ipc
        AND (invoice_type = 'cancellation'
             OR (invoice_type = 'sale' AND quantity > 0 AND price > 0)))        AS option_b_before,
    COUNT(DISTINCT stock_code_upper) FILTER (WHERE new_ipc
        AND (invoice_type = 'cancellation'
             OR (invoice_type = 'sale' AND quantity > 0 AND price > 0)))        AS option_b_after
FROM flagged
"""
scope = one_row_dict(scope_sql)
dim_rows_after = current_dim_rows()
show_before_after(
    "10b. Product-code scope (distinct codes; before = OLD flag, after = NEW flag):",
    [
        "Sale or cancellation lines, pre-Option-B rule (old dim scope; after = expected 5,109)",
        "Option B rule: valid sale or cancellation lines (new dim scope; after = expected 4,739)",
        "dim_product rows in the database (after = as built by the ETL run)",
    ],
    [
        scope["pre_b_before"],
        scope["option_b_before"],
        "not stored",
    ],
    [
        scope["pre_b_after"],
        scope["option_b_after"],
        "not built" if dim_rows_after is None else dim_rows_after,
    ],
)
print(f"dim_product rows in the database now matches Option B scope: "
      f"{'n/a' if dim_rows_after is None else dim_rows_after == scope['option_b_after']}")

con.close()
