-- 06_dim_customer_add_cancellations_only.sql
-- Appends ONE row to dim_customer: customer_key -2.
-- Meaning: a customer with cancellations only. The customer ID is on a product cancellation
-- line but on no valid sale line, so it is not in dim_customer (issue 003, Decision 2:
-- 87 lines, 23 customer IDs).
-- country is 'Unknown', the same as the -1 row (sql/02:86). The meaning of -2 is carried by
-- this file and the docs, not by a label column.
-- Idempotent: the WHERE NOT EXISTS means a second run adds nothing (one -2 row only).
-- Does NOT touch the original rows (the 5,853 rows built by sql/02).
-- Flags and dates are NULL: "not observed", not zero (CLAUDE.md section 6).
-- Run by etl/09_add_dim_customer_minus2.py. Must run before etl/10 (fact_cancellations).
-- Re-run this after ANY rerun of etl/04: sql/02 replaces dim_customer and drops this row.

-- Explicit column list: values are matched to columns by name, not by position.
INSERT INTO dim_customer (
    customer_key,
    country,
    first_order_ts,
    last_order_ts,
    order_count,
    cohort_month,
    is_cohort_excluded,
    is_funnel_eligible,
    churn_status
)
SELECT
    -2          AS customer_key,
    'Unknown'   AS country,
    NULL        AS first_order_ts,
    NULL        AS last_order_ts,
    NULL        AS order_count,
    NULL        AS cohort_month,
    NULL        AS is_cohort_excluded,
    NULL        AS is_funnel_eligible,
    NULL        AS churn_status
FROM (SELECT 1) AS one_row_source
WHERE NOT EXISTS (
    SELECT 1 FROM dim_customer WHERE customer_key = -2
);
