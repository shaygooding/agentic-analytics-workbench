-- 03_dim_product.sql
-- Builds dim_product from silver_transactions.
-- Grain: one row per distinct (upper-cased) product code that appears on
--   a valid sale line OR a cancellation line, where is_product_code = TRUE.
--   These are the lines the fact tables will hold.
-- Why: Option B, approved by Shay on 2026-11-09 (team/decisions.md, entry
--   2026-11-09; docs/issues/001-unknown-product-codes.md). Non-product codes
--   (postage, manual, discounts, bank charges, gift vouchers, etc.) are left
--   out on both sides. Zero-price, no-customer junk sale lines (the source
--   of the 352 NULL-description "Unknown description" codes) are not valid
--   sale lines, so they no longer create product rows on their own.
--   Note: any cancellation line on a product code still counts, whatever
--   its price. Expected row count: 4,739 = 5,109 - 352 - 18 (bridge in
--   analysis/05_check_unknown_products.py section 8a: old scope, minus the
--   352 newly-product codes, minus the 18 described codes dropped by Option B).
--   Checked by re-run; see section 8c for the 18 codes.
-- Description = most common description, counted on valid sale lines first.

CREATE OR REPLACE TABLE dim_product AS

WITH
-- 1. Lines that define a product: valid sale lines plus cancellation lines,
--    both limited to real product codes. The is_product_code filter is
--    written out for both sides on purpose, so it holds even if the
--    definition of is_valid_sale_line changes later. Other sale lines
--    (zero price, quantity <= 0) and bad-debt lines are left out.
product_lines AS (
    SELECT stock_code, description, is_valid_sale_line
    FROM silver_transactions
    WHERE is_product_code
      AND (is_valid_sale_line OR invoice_type = 'cancellation')
),

-- 2. How often each description is used for each code.
--    valid_lines = uses on valid sales (clean); all_lines = uses on valid sales plus product cancellations.
description_counts AS (
    SELECT
        stock_code,
        description,
        COUNT(*) FILTER (WHERE is_valid_sale_line) AS valid_lines,
        COUNT(*)                                   AS all_lines
    FROM product_lines
    WHERE description IS NOT NULL
    GROUP BY stock_code, description
),

-- 3. Rank descriptions within each code: most valid-sale uses first,
--    then most total uses, then alphabetical (tie-break, deterministic)
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY stock_code
            ORDER BY valid_lines DESC, all_lines DESC, description
        ) AS rn
    FROM description_counts
),

-- 4. Per-code summary: how many descriptions, how many valid sale lines
code_summary AS (
    SELECT
        stock_code,
        COUNT(DISTINCT description)                AS n_descriptions,
        COUNT(*) FILTER (WHERE is_valid_sale_line) AS valid_sale_lines
    FROM product_lines
    GROUP BY stock_code
)

-- 5. One row per code with its winning description.
--    LEFT JOIN keeps codes whose descriptions are all NULL.
SELECT
    s.stock_code                                    AS product_key,
    COALESCE(r.description, 'Unknown description')  AS description,
    s.n_descriptions,
    s.valid_sale_lines,
    (s.valid_sale_lines > 0)                        AS has_valid_sales
FROM code_summary s
LEFT JOIN ranked r
  ON r.stock_code = s.stock_code
 AND r.rn = 1;