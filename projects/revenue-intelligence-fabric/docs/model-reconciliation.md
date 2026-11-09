# Model reconciliation (step 7: dimension and fact tables)

Built from `silver_transactions` (see `silver-reconciliation.md`).

## dim_customer

**Date:** 2026-11-08
**SQL:** `sql/02_dim_customer.sql`
**Runner:** `etl/04_build_dim_customer.py`
**Grain:** one row per customer with at least one valid sale line, plus one
"Unknown" row (key -1) for valid lines with no customer ID.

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