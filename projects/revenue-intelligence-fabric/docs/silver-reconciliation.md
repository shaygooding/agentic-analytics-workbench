# Silver reconciliation (step 7, table 1)

**Date:** 2026-11-08
**Updated:** 2026-11-09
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
starts with "Dotcomgiftshop Gift Voucher". Code 22016 has no valid sales. Its other two lines (invoices 496253 and 518495)
have no description and a price of £0.00, so they are not valid sales either.
Under Option B, code 22016 is not in `dim_product`. See `analysis/05` sections
8b (code 22016 counts and membership) and 2 (its lines).
Check: gift voucher (£) lines still valid = 0.
Found with `analysis/03_check_voucher_line.py`.

## Update 2026-11-09: upper-cased stock codes and the NULL-description fix
**Short answer:** two small fixes to `sql/01_clean_transactions.sql`. Silver row
counts and revenue did not change.

1. **Stock codes are now upper-cased.** `stock_code` is `UPPER(TRIM(StockCode))`,
   so the same product written in two cases (for example `85123A` and `85123a`)
   is one code. The new column `stock_code_raw` keeps the original
   `TRIM(StockCode)` text for tracing. The non-product code list was updated to
   match: `m` is now `M`, and gift codes are `GIFT_0001_...`.
2. **`is_product_code` no longer returns NULL.** The gift voucher description
   test is now `COALESCE(description, '') NOT LIKE 'Dotcomgiftshop Gift Voucher%'`.
   Before, a line with no description made the whole flag NULL ("unknown"),
   and a NULL flag is not counted as a product. Now a missing description just
   means "not a voucher".

**What moved (all 1,033,036 silver lines, old flag vs new flag, analysis/05 §1):**

| Old flag | New flag | Lines | Of which no description |
|---|---|---:|---:|
| NULL | TRUE | 4,242 | 4,242 |
| TRUE | TRUE | 1,022,980 | 0 |
| FALSE | FALSE | 5,814 | 33 |

- 4,242 lines changed from NULL to TRUE. Every one has no description (§1).
- No line moved between TRUE and FALSE (§1).
- `is_product_code` now has TRUE on 1,027,222 lines and FALSE on 5,814 lines,
  out of 1,033,036 (§1). It matches the rebuilt silver table.
- None of the 4,242 lines is a valid sale line: all are priced at £0.00 and
  none has a customer ID (§5). That is why revenue did not move.

**Reconciliation is unchanged.** Rebuilding silver gave the same counts as
above: bronze 1,067,371; after overlap 1,044,848; silver 1,033,036; valid sale
lines 1,003,343; excluded 10,583 (`etl/03_build_silver.py` run output,
2026-11-09). Revenue before and after is identical (analysis/05 §10a):

| Measure | Before | After |
|---|---:|---:|
| Valid sale lines | 1,003,343 | 1,003,343 |
| Product cancellation lines | 17,914 | 17,914 |
| Gross revenue (£) | 19,644,510.34 | 19,644,510.34 |
| Cancelled revenue (£) | 716,425.97 | 716,425.97 |
| Net revenue (£) | 18,928,084.37 | 18,928,084.37 |

The silver table was checked against the rebuilt numbers and all four matched
(§10a). Why the 4,242 lines mattered for `dim_product`: see
`model-reconciliation.md` and `docs/issues/001-unknown-product-codes.md`.