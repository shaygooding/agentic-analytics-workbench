# Silver reconciliation (step 7, table 1)

**Date:** 2026-11-08
**SQL:** `sql/01_clean_transactions.sql`
**Runner:** `etl/03_build_silver.py`
**Table:** `silver_transactions`, one row per unique invoice line.
All invoice types are kept and tagged with flags; later tables filter on them.

## Row reconciliation: bronze -> silver
| Step | Rows | Removed | Status |
|---|---:|---:|---|
| Bronze | 1,067,371 | - | PASS |
| After overlap rule (sheet 1 before 2010-12-10, sheet 2 from then on) | 1,044,848 | 22,523 | PASS |
| After exact-duplicate removal (8 source columns) | 1,033,036 | 11,812 | PASS |

Total removed: 34,335, matching the bronze duplicate count.

## Silver rows by invoice type
| Invoice type | Rows |
|---|---:|
| sale | 1,013,926 |
| cancellation | 19,104 |
| bad_debt | 6 |
| **Total** | **1,033,036** |

Cancellations fell from 19,494 (bronze) to 19,104 because 390 cancellation rows were duplicates.

## Valid sale lines
Valid = sale invoice AND product code AND quantity > 0 AND price > 0.

| Measure | Rows |
|---|---:|
| Valid sale lines | 1,003,343 |
| ...missing customer_id (kept for revenue, key -1, excluded from customer metrics) | 226,760 (22.6%) |

## Excluded sale lines (each line counted once, first matching rule)
| Reason | Rows |
|---|---:|
| Non-product code | 4,618 |
| Quantity <= 0 | 3,393 |
| Price <= 0 | 2,572 |
| **Total** | **10,583** |

## Decision: gift vouchers excluded by description too
One £100 gift voucher line (invoice 562113, 2011-08-02, no customer ID) was keyed
under real product code 22016 at £83.33 (£100 less 20% VAT). A code-only rule
counted it as product revenue. Vouchers are now also excluded when the description
starts with "Dotcomgiftshop Gift Voucher". Code 22016's other sales are unaffected.
Check: gift voucher (£) lines still valid = 0.
Found with `analysis/03_check_voucher_line.py`.