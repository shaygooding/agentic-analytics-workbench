# Model reconciliation (step 7: dimension and fact tables)

Built from `silver_transactions` (see `silver-reconciliation.md`).

## dim_customer

**Date:** 2026-11-08
**SQL:** `sql/02_dim_customer.sql`
**Runner:** `etl/04_build_dim_customer.py`
**Grain:** one row per customer with at least one valid sale line, plus one
"Unknown" row (key -1) for valid lines with no customer ID.

**Key meanings (Issue 003, Decision 2; added 2026-12-02).** -1 = no customer ID recorded.
-2 = customer with cancellations only (the 87 cancellation lines, 23 IDs, whose ID is on no
valid sale line; one row added by `etl/09_add_dim_customer_minus2.py`, so `dim_customer`
has 5,854 rows). Customer measures use `customer_key > 0`, not `customer_key <> -1`
(`docs/metric-definitions.md`, section 1).

### Structure checks
| Check | Actual | Expected | Status |
|---|---:|---:|---|
| Dim rows | 5,853 | 5,852 known + 1 Unknown | PASS |
| Distinct keys | 5,853 | = dim rows | PASS |
| Unknown (-1) rows | 1 | 1 | PASS |
| Churned + censored | 5,852 | = known customers | PASS |

### Customer flags (known customers)
| Flag | Customers |
|---|---:|
| Repeat customers (2+ orders) | 4,234 (72.4%, matches raw profile) |
| Dec 2009 cohort (excluded, left-censoring) | 952 |
| Funnel eligible | 3,992 |
| Churn status: churned | 2,735 |
| Churn status: censored (last order on/after 2011-08-11) | 3,117 |

### Decisions
- **Country = country on the customer's first valid order.** 12 customers (0.2%)
  bought under 2+ countries. First-order country matches the first-order framing
  of the churn drivers.
- **Funnel eligibility excludes the Dec 2009 cohort** (definition change, logged in
  `metric-definitions.md`). Funnel eligible went from 4,944 to 3,992. Changed before
  any funnel results were calculated.
## dim_product

**Date:** 2026-11-09
**SQL:** `sql/03_dim_product.sql`
**Runner:** `etl/05_build_dim_product.py`
**Grain:** one row per distinct upper-cased product code that appears on a valid
sale line or a cancellation line, with `is_product_code` = TRUE on both sides
(Option B, `team/decisions.md`, 2026-11-09). The description is the most common
one, counted on valid sale lines first.

### Structure checks
| Check | Actual | Expected | Status |
|---|---:|---:|---|
| Dim rows | 4,739 | = Option B scope, 4,739 distinct codes (analysis/05 §8a) | PASS |
| Distinct keys | 4,739 | = dim rows (etl/05 run output) | PASS |
| Valid sale lines with no dim match | 0 | 0 (etl/05 run output) | PASS |
| Product cancellation lines with no dim match | 0 | 0 (etl/05 run output) | PASS |
| Rows with "Unknown description" | 0 | 0 (analysis/05 §7; etl/05 run output) | PASS |
| Code groups differing only by case | 0 | 0 (etl/05 run output) | PASS |

### Count bridge (distinct codes, analysis/05 §8a)
| Step | Codes |
|---|---:|
| Old scope (before Option B): sale or cancellation lines, product code | 5,109 |
| minus: newly-product codes in the old scope (zero-price, no-customer, no-description lines) | 352 |
| minus: described codes dropped by Option B | 18 |
| **= dim_product rows** | **4,739** |

The bridge equals the Option B scope and the rows in the database (§8a).

### Product flags
| Flag | Codes |
|---|---:|
| Cancellation-only products (`has_valid_sales` = false) | 14 |
| Codes with 2+ descriptions | 600 (12.7% of 4,739; analysis/05 §9i) |

14 codes appear only on product-code cancellation lines (no valid sale lines); has_valid_sales = false (etl/05 run output).

### Revenue is unchanged by the product scope work (analysis/05 §10a)
| Measure | Before | After |
|---|---:|---:|
| Gross revenue (£), valid sale lines | 19,644,510.34 | 19,644,510.34 |
| Cancelled revenue (£), product cancellation lines | 716,425.97 | 716,425.97 |
| Net revenue (£) | 18,928,084.37 | 18,928,084.37 |

### Decisions
- **Option B.** The 352 junk codes are left out, so `has_valid_sales` = false
  means one thing only: the code appears only on product-code cancellation lines, with no valid sale lines.
- **The 18 described codes dropped.** Shay confirmed this on 2026-11-09. They sit
  only on zero-price, no-customer stock-adjustment lines (for example "given
  away", "damages"), so no fact row will point to them (analysis/05 §8c).
- **Follow-up rule.** The future cancellations fact table must use the same
  `is_product_code = TRUE` filter so every row joins to `dim_product`.
