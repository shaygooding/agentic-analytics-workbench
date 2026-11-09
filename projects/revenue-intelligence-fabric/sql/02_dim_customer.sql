-- 02_dim_customer.sql
-- Builds dim_customer from silver_transactions.
-- Grain: one row per customer, plus one 'Unknown' row (key -1)
-- for valid sale lines with no customer ID.
-- Flags follow docs/metric-definitions.md exactly.

CREATE OR REPLACE TABLE dim_customer AS

WITH
-- 1. Only valid sale lines with a known customer count toward customer facts
valid_lines AS (
    SELECT *
    FROM silver_transactions
    WHERE is_valid_sale_line
      AND customer_id IS NOT NULL
),

-- 2. One row per customer: first order, last order, number of orders
customer_orders AS (
    SELECT
        customer_id,
        MIN(invoice_ts)         AS first_order_ts,
        MAX(invoice_ts)         AS last_order_ts,
        COUNT(DISTINCT invoice) AS order_count
    FROM valid_lines
    GROUP BY customer_id
),

-- 3. Country from each customer's FIRST valid order.
--    ROW_NUMBER numbers each customer's lines from earliest to latest;
--    rn = 1 is the first. Invoice and country break ties so the
--    result is the same every run (deterministic).
first_order_country AS (
    SELECT customer_id, country
    FROM (
        SELECT
            customer_id,
            country,
            ROW_NUMBER() OVER (
                PARTITION BY customer_id
                ORDER BY invoice_ts, invoice, country
            ) AS rn
        FROM valid_lines
    ) numbered
    WHERE rn = 1
),

-- 4. Combine and add the metric-definition flags
known_customers AS (
    SELECT
        o.customer_id                                   AS customer_key,
        c.country,
        o.first_order_ts,
        o.last_order_ts,
        o.order_count,
        -- Cohort = month of first valid order
        CAST(DATE_TRUNC('month', o.first_order_ts) AS DATE) AS cohort_month,
        -- Exclude the Dec 2009 cohort (left-censoring)
        (CAST(DATE_TRUNC('month', o.first_order_ts) AS DATE) = DATE '2009-12-01')
                                                        AS is_cohort_excluded,
        -- Funnel: first order on or before 2011-06-09 (6+ months follow-up)
        -- AND not in the Dec 2009 cohort (left-censoring; see change log).
        -- "< June 10 at midnight" includes all of June 9.
        (o.first_order_ts < TIMESTAMP '2011-06-10 00:00:00'
         AND CAST(DATE_TRUNC('month', o.first_order_ts) AS DATE) <> DATE '2009-12-01')
                                                        AS is_funnel_eligible,
        -- Churn (120-day window, data ends 2011-12-09):
        -- last order on/after 2011-08-11 = not enough follow-up = censored
        CASE
            WHEN o.last_order_ts >= TIMESTAMP '2011-08-11 00:00:00' THEN 'censored'
            ELSE 'churned'
        END                                             AS churn_status
    FROM customer_orders o
    JOIN first_order_country c
      ON o.customer_id = c.customer_id
)

SELECT * FROM known_customers

UNION ALL

-- 5. The 'Unknown customer' row. Revenue lines with no customer ID
--    link here; customer metrics filter it out (customer_key <> -1).
SELECT
    -1          AS customer_key,
    'Unknown'   AS country,
    NULL, NULL, NULL, NULL, NULL, NULL, NULL;