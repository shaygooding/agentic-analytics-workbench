-- 07_fact_cancellations.sql
-- Builds fact_cancellations from silver_transactions.
-- Grain: one row = one product line on one cancellation ("C") invoice.
-- Scope: C lines with is_product_code = TRUE (Option B; issue 003 Decision 1).
--        The 1,190 non-product C lines are NOT here; they are excluded and reported.
-- Key: cancellation_line_id = ROW_NUMBER over the same 8 silver columns used in fact_sales.
-- Not linked to fact_sales: no column in the data supports that link.
-- customer_key (issue 003, Decision 2):
--     -1  customer_id is NULL (328 lines)
--     -2  customer_id is not in dim_customer (87 lines, 23 IDs); needs the -2 row from sql/06
--      n  customer_id, when it is in dim_customer
-- Money: price and line_amount are exact DECIMAL(18,3) (issue 003, Decision 6, line 48). line_amount is
--        quantity x price, negative as recorded on cancellations.
-- Run by etl/10_build_fact_cancellations.py, after etl/09 (the -2 row must exist).

CREATE OR REPLACE TABLE fact_cancellations AS

WITH
-- 1. Product cancellation lines only (same filter as dim_product scope, Option B).
product_cancellation_lines AS (
    SELECT *
    FROM silver_transactions
    WHERE invoice_type = 'cancellation'
      AND is_product_code
),

-- 2. Number each line with the same 8 defining columns as fact_sales.
numbered_cancellation_lines AS (
    SELECT
        ROW_NUMBER() OVER (
            ORDER BY invoice, stock_code_raw, description, quantity,
                     invoice_ts, price, customer_id, country
        ) AS cancellation_line_id,
        *
    FROM product_cancellation_lines
)

-- 3. Final columns. Money cast to DECIMAL(18,3) before arithmetic.
SELECT
    cancellation_line_id,
    invoice,
    stock_code                                              AS product_key,
    stock_code_raw,
    CASE
        WHEN customer_id IS NULL THEN -1
        WHEN EXISTS (
            SELECT 1 FROM dim_customer AS d
            WHERE d.customer_key = numbered_cancellation_lines.customer_id
        ) THEN customer_id
        ELSE -2
    END                                                     AS customer_key,
    customer_id,
    CAST(invoice_ts AS DATE)                                AS date_key,
    invoice_ts,
    quantity,
    CAST(price AS DECIMAL(18, 3))                           AS price,
    CAST(
        CAST(quantity AS DECIMAL(18, 3)) * CAST(price AS DECIMAL(18, 3))
        AS DECIMAL(18, 3)
    )                                                       AS line_amount
FROM numbered_cancellation_lines;
