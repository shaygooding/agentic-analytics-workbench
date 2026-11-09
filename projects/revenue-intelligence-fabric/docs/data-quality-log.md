# Data quality log

## Bronze layer checks

- Run: 2026-11-08 18:03
- Table: `bronze_online_retail` (local DuckDB, all columns loaded as text)
- Script: `etl/02_dq_checks_bronze.py`
- Expected values come from `docs/data-profile-raw.md`.
- Date range: 2009-12-01 07:45:00 to 2011-12-09 12:50:00

| Check | Actual | Expected | Status |
|---|---:|---:|---|
| Total rows | 1,067,371 | 1,067,371 | PASS |
| Overlap rows (Dec 1-9, 2010) in sheet 'Year 2009-2010' | 22,523 | - | INFO |
| Overlap rows (Dec 1-9, 2010) in sheet 'Year 2010-2011' | 22,523 | - | INFO |
| Exact duplicate rows (8 source columns, incl. overlap) | 34,335 | 34,335 | PASS |
| Cancellation rows (Invoice starts with 'C') | 19,494 | 19,494 | PASS |
| Bad-debt adjustment rows (Invoice starts with 'A') | 6 | 6 | PASS |
| Invoices that are not digits, 'C...', or 'A...' (should be 0) | 0 | 0 | PASS |
| Rows missing Customer ID | 243,007 | - | INFO |
| Quantity values that fail to convert to a number (should be 0) | 0 | 0 | PASS |
| Price values that fail to convert to a number (should be 0) | 0 | 0 | PASS |
| InvoiceDate values that fail to convert to a timestamp (should be 0) | 0 | 0 | PASS |
| Non-cancellation rows with Quantity <= 0 | 3,457 | 3,457 | PASS |
| Rows with Price <= 0 | 6,225 | - | INFO |
| Rows with non-product stock codes (list + gift_0001_*) | 5,925 | - | INFO |
| Rows with DCGS* stock codes (real products: KEEP) | 158 | - | INFO |
| Descriptions with the encoding glitch 'Â£' | 0 | - | INFO |

Status key: PASS = matches profile; CHECK = differs from profile, investigate; INFO = no profile number to compare.
