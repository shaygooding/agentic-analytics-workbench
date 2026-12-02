-- 04_dim_date.sql
-- Builds dim_date: one row per calendar day, as a continuous range.
-- Grain: one row = one calendar date. Key: date_key (DATE).
-- Generated from the date range, NOT from the distinct fact dates, because
-- 135 days have no fact rows (issue 003, line 160).
-- Range: 2009-12-01 to 2011-12-09 inclusive (data-quality-log.md:9). Expected 739 rows
-- (issue 003, line 160).
-- Run by etl/07_build_dim_date.py.

CREATE OR REPLACE TABLE dim_date AS

WITH
-- 1. One row per calendar day, both ends included.
--    generate_series makes the range; CAST keeps the type as DATE.
calendar_days AS (
    SELECT CAST(day_value AS DATE) AS date_key
    FROM generate_series(DATE '2009-12-01', DATE '2011-12-09', INTERVAL 1 DAY) AS t(day_value)
)

-- 2. Add the calendar parts used for grouping by month.
SELECT
    date_key,
    CAST(EXTRACT(year FROM date_key) AS INTEGER)       AS year_number,
    CAST(EXTRACT(month FROM date_key) AS INTEGER)      AS month_number,
    CAST(DATE_TRUNC('month', date_key) AS DATE)        AS month_start,
    -- December 2011 is partial: the data ends on 2011-12-09
    -- (metric-definitions.md section 4). Flagged, not removed.
    (CAST(DATE_TRUNC('month', date_key) AS DATE) = DATE '2011-12-01')
                                                       AS is_partial_month
FROM calendar_days;
