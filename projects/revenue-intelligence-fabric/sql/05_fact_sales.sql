-- 05_fact_sales.sql
-- Builds fact_sales from silver_transactions.
-- Grain: one row = one product line on one invoice (valid sale lines only).
-- Key: sales_line_id = ROW_NUMBER over the 8 silver columns that define a unique line:
--      invoice, stock_code_raw, description, quantity, invoice_ts, price, customer_id, country.
-- Money: price and line_amount are exact DECIMAL(18,3) (issue 003, Decision 6, line 48).
--        Scale 3 is the smallest scale at which every silver price is exact under the etl/08
--        test (a data-intake choice; see etl/08).
--        Precision 18 holds the largest |line_amount| (about 168,470) with room to spare.
-- customer_key: customer_id, or -1 when customer_id is NULL (issue 003, Decision 2).
-- Keeps the raw customer_id, invoice_ts, and the stock code as product_key (= stock_code).
-- Run by etl/08_build_fact_sales.py, after the lossless-scale proof passes.

CREATE OR REPLACE TABLE fact_sales AS

WITH
-- 1. Only valid sale lines are sales (revenue). C lines never reach this table.
valid_sale_lines AS (
    SELECT *
    FROM silver_transactions
    WHERE is_valid_sale_line
),

-- 2. Number each line. The ORDER BY uses all 8 defining columns, so the number is the
--    same on every run. Silver's duplicate removal makes these 8-column tuples unique.
numbered_sale_lines AS (
    SELECT
        ROW_NUMBER() OVER (
            ORDER BY invoice, stock_code_raw, description, quantity,
                     invoice_ts, price, customer_id, country
        ) AS sales_line_id,
        *
    FROM valid_sale_lines
)

-- 3. Final columns. Money is cast to DECIMAL(18,3) before any arithmetic.
--    line_amount = quantity x price, computed in DECIMAL, not taken from silver's DOUBLE.
SELECT
    sales_line_id,
    invoice,
    stock_code                                              AS product_key,
    stock_code_raw,
    -- -1 = no customer ID recorded on this line (Decision 2).
    CASE WHEN customer_id IS NULL THEN -1 ELSE customer_id END AS customer_key,
    customer_id,
    CAST(invoice_ts AS DATE)                                AS date_key,
    invoice_ts,
    quantity,
    CAST(price AS DECIMAL(18, 3))                           AS price,
    CAST(
        CAST(quantity AS DECIMAL(18, 3)) * CAST(price AS DECIMAL(18, 3))
        AS DECIMAL(18, 3)
    )                                                       AS line_amount
FROM numbered_sale_lines;
