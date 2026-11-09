-- 01_clean_transactions.sql
-- Builds silver_transactions from bronze_online_retail.
-- Grain: one row per unique invoice line (after overlap + dedupe).
-- Keeps ALL invoice types and tags them with flags; later tables filter.
-- Written as DuckDB SQL (uses CREATE OR REPLACE TABLE and TRY_CAST).
-- Only DuckDB is used to run it. It has not been tested on any other engine.

CREATE OR REPLACE TABLE silver_transactions AS

WITH
-- 1. Resolve the Dec 1-9 2010 overlap between the two Excel sheets:
--    sheet 1 owns dates before 2010-12-10, sheet 2 owns dates from then on.
overlap_resolved AS (
    SELECT *
    FROM bronze_online_retail
    WHERE (source_sheet = 'Year 2009-2010'
           AND CAST(InvoiceDate AS TIMESTAMP) <  TIMESTAMP '2010-12-10 00:00:00')
       OR (source_sheet = 'Year 2010-2011'
           AND CAST(InvoiceDate AS TIMESTAMP) >= TIMESTAMP '2010-12-10 00:00:00')
),

-- 2. Drop exact duplicates, compared on the 8 source columns as raw text
--    (before any type conversion, so "exact" really means exact).
deduped AS (
    SELECT DISTINCT
        Invoice, StockCode, Description, Quantity,
        InvoiceDate, Price, "Customer ID", Country
    FROM overlap_resolved
),

-- 3. Convert text to real types and give columns clean names.
typed AS (
    SELECT
        TRIM(Invoice)                          AS invoice,
        -- Upper-case codes: code pairs differed only by case (e.g. 85123A /
        -- 85123a) and were the same product, which is why upper-casing was added.
        -- Reproduced on today's silver: 170 code pairs on raw codes (TRIM
        -- only, case kept) over dim-scope lines (is_product_code AND (valid
        -- sale OR cancellation)); 172 on sale or cancellation product lines;
        -- 173 on all silver lines. The scope of the original analysis/04 run
        -- is not recorded. See analysis/04_check_case_codes.py.
        -- Raw code kept for traceability.
        UPPER(TRIM(StockCode))                 AS stock_code,
        TRIM(StockCode)                        AS stock_code_raw,
        TRIM(Description)                      AS description,
        -- Text -> DOUBLE -> INTEGER handles both "6" and "6.0"
        CAST(CAST(Quantity AS DOUBLE) AS INTEGER) AS quantity,
        CAST(Price AS DOUBLE)                  AS price,
        CAST(InvoiceDate AS TIMESTAMP)         AS invoice_ts,
        -- TRY_CAST: blank or missing IDs become NULL instead of erroring.
        -- Handles "13085" and "13085.0" (pandas sometimes adds .0).
        TRY_CAST(TRY_CAST("Customer ID" AS DOUBLE) AS INTEGER) AS customer_id,
        TRIM(Country)                          AS country
    FROM deduped
),

-- 4. Tag each line: what kind of invoice, and is it a real product?
flagged AS (
    SELECT
        *,
        quantity * price AS line_amount,
        CASE
            WHEN invoice LIKE 'C%' THEN 'cancellation'
            WHEN invoice LIKE 'A%' THEN 'bad_debt'
            ELSE 'sale'
        END AS invoice_type,
        -- Non-product codes from the profile. Codes are upper-cased in
        -- 'typed', so 'm' is now 'M' and gift codes are 'GIFT_0001_...'.
        -- DCGS* codes are real products and are NOT in this list.
        -- Gift vouchers are also excluded BY DESCRIPTION: one voucher line
        -- (invoice 562113) was keyed under product code 22016.
        (stock_code NOT IN ('POST', 'DOT', 'M', 'C2', 'D', 'S',
                            'BANK CHARGES', 'ADJUST', 'AMAZONFEE',
                            'PADS', 'CRUK', 'B', 'TEST001')
         AND stock_code NOT LIKE 'GIFT_0001_%'
         AND COALESCE(description, '') NOT LIKE 'Dotcomgiftshop Gift Voucher%') AS is_product_code
    FROM typed
)

-- 5. Final flag: a valid sale line, the only lines that count as revenue.
SELECT
    *,
    (invoice_type = 'sale'
     AND is_product_code
     AND quantity > 0
     AND price > 0) AS is_valid_sale_line
FROM flagged;