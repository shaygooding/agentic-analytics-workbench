# Metric Definitions

These definitions were written **before** building the model or looking at retention,
funnel, or churn results, so the results can't shape the definitions. Every SQL table
and DAX measure in this project must match this file exactly. If a definition changes,
the change and the reason are recorded in the change log at the bottom.

Counts in brackets come from the raw data profile (`docs/data-profile-raw.md`).

---

## 1. What counts as a valid sale

A row is a **valid sale line** only if ALL of these are true:

| Rule | Why | Rows affected (raw) |
|---|---|---|
| Sheet overlap removed: keep sheet 1 through 2010-12-09, sheet 2 from 2010-12-10 | Sheet 2 repeats Dec 1–9, 2010 | 22,523 |
| Exact duplicate rows removed (all 8 columns identical) | Same line recorded twice | 34,335 total, including overlap |
| Invoice number is digits only | "C" = cancellation, "A" = bad-debt adjustment | 19,494 C, 6 A |
| Quantity > 0 | Non-cancel rows with quantity ≤ 0 are stock write-offs, not sales | 3,457 |
| Price > 0 | Price 0 = free or unpriced; price < 0 = adjustments | 6,202 zero, 5 negative |
| Stock code is a real product | Excludes postage, fees, manual entries, discounts, samples, vouchers, tests | about 6,000 (see list) |

**Non-product codes excluded:** POST, DOT, M, C2, D, S, BANK CHARGES, ADJUST,
AMAZONFEE, PADS, CRUK, B, TEST001, and all gift vouchers (`GIFT_0001_*`).
Codes are upper-cased before the check, so the lower-case `m` is handled as `M`.
**Kept as products:** `DCGS…` codes (real items sold on the dotcom shop).
`DCGS0067` and `DCGS0073` are not in `dim_product`, but only because they have
no valid sale line and no product cancellation line (only zero-price,
no-customer adjustment lines), not because they are non-products
(analysis/05 §8c).

**Gift vouchers by description.** A line whose description starts
"Dotcomgiftshop Gift Voucher" is not a product, even when its code looks like a
product. Example: code 22016 on invoice 562113 (analysis/05 §2). A missing
description counts as "not a voucher" (`COALESCE(description, '')`).

### 1a. What a product is (`dim_product`)

A **product** is one distinct upper-cased stock code that appears on a valid
sale line or on a cancellation line, with `is_product_code` = TRUE applied on
both sides. `dim_product` has one row per product: 4,739 rows (analysis/05 §8a).

- **Scope rule:** `is_product_code` = TRUE is applied to sale lines and to
  cancellation lines. Non-product codes (postage, manual, discount, bank
  charges, and so on) are out on both sides.
- **Follow-up rule:** the future cancellations fact table uses the same
  `is_product_code` = TRUE filter, so every row in it joins to `dim_product`.
- **Description:** the most common description, counted on valid sale lines first.
  Current rule (sql/03_dim_product.sql lines 52-55): within each code, descriptions
  are ranked by (1) most uses on valid sale lines, then (2) most uses on scope
  lines (valid sale lines plus product cancellation lines), then (3) alphabetical
  order of the description text. The top-ranked one wins. NULL descriptions are
  never counted (sql/03_dim_product.sql line 43). If a code has no non-NULL description, it gets the fallback
  'Unknown description' (line 73).
- **`has_valid_sales`:** false only for a product that has cancellation lines
  but no valid sale line (14 products, `etl/05` run output).

A **valid order** is an invoice with at least one valid sale line.

**Cancellations** ("C" invoices) are kept in a separate table so cancelled revenue can
be reported, but they never count as orders.

**Customer keys (`customer_key`).** Three meanings, set by Issue 003 Decision 2:

| Key | Meaning | Where it appears |
|---|---|---|
| -1 | No customer ID recorded on the line ("Unknown customer") | `fact_sales`, `fact_cancellations`, and `dim_customer` (one row) |
| -2 | Customer with cancellations only (ID not in dim_customer): the ID is on a cancellation line but on no valid sale line | `fact_cancellations` and `dim_customer` (one row, added by `etl/09`) |
| > 0 | A known customer (the customer ID) | Both facts and `dim_customer` |

**Rule for customer measures: use `customer_key > 0`.** A filter of `customer_key <> -1`
would also count the -2 row as a customer (a difference of 1 today; Issue 003 check 4v).
Customer counts, known_customer_orders, retention and churn all use `customer_key > 0`.

**Missing Customer ID** rows [243,007 rows, 15.4% of revenue] stay in revenue totals
and link to the -1 row ("Unknown customer", customer key = -1). They are excluded from
every customer-level metric.

**Order figures (Issue 003 Decision 3).** Two named figures, never just "orders":
- `total_orders` = distinct invoices on valid sale lines, all customer keys (including -1).
- `known_customer_orders` = the same, only where `customer_key > 0`. Retention and churn use this one.

---

## 2. Revenue metrics

| Metric | Definition |
|---|---|
| Gross Revenue | Sum of Quantity × Price over valid sale lines |
| Cancelled Revenue | Sum of \|Quantity × Price\| over cancellation lines with product codes |
| Net Revenue | Gross Revenue − Cancelled Revenue |
| Orders | Count of distinct valid orders |
| Average Order Value (AOV) | Gross Revenue ÷ Orders |

Currency: British pounds (GBP), as recorded. No currency conversion.

---

## 3. Customer metrics (known customers only)

| Metric | Definition |
|---|---|
| Customer | A distinct Customer ID with at least one valid order |
| Active Customer (in a period) | Customer with at least one valid order in that period |
| First Order Date | Date of the customer's earliest valid order |
| Repeat Purchase Rate | Customers with 2+ valid orders ÷ all customers |

---

## 4. Cohort retention

- **Cohort** (a group of customers who started at the same time) = the calendar month
  of the customer's first valid order.
- **Retention in month N** = share of a cohort's customers with at least one valid
  order in the Nth calendar month after their first-order month (month 0 = first month).
- **Excluded cohort: December 2009.** The data begins that month, so customers who had
  been buying for years look new. This is left-censoring (we can't see before the data
  starts).
- **Partial month: December 2011** only has data through Dec 9. It is shown but marked
  as partial, and is not used in month-over-month trend comparisons.

---

## 5. Purchase-depth funnel

- **Stages:** customers reaching 1+, 2+, 3+, and 5+ valid orders.
- **Stage conversion** = customers at a stage ÷ customers at the previous stage.
- **Time to second order** = days from the first valid order to the second.
- **Eligibility:** only customers whose first order is on or before **2011-06-09**
  (at least 6 months of follow-up), so recent customers aren't counted as "stuck" just
  because they haven't had time. **The December 2009 cohort is also excluded**, for the
  same left-censoring reason as in cohort retention: their "first order" is often not
  their real first order, which would overstate conversion from 1st to 2nd order.

---

## 6. Churn

> **Churn window: 120 days. CONFIRMED** in Step 3b (`docs/churn-window-check.md`).
> Rule set in advance: smallest of 90 / 120 / 180 days covering at least 80% of gaps
> between consecutive orders. Result: 90 days covered 76.6% (too short); 120 days
> covered 83.2%. Median gap between orders: 36 days.

- **Churned customer:** no valid order within 120 days after their most recent order,
  and at least 120 days of data exist after that order.
- **Active (censored) customer:** last order is within 120 days of the data end
  (2011-12-09), meaning on or after 2011-08-11. We can't tell yet whether they
  churned. In survival analysis (time-to-event modeling) these customers are
  censored, meaning their clock is still running.
- **Period churn rate (for the dashboard):** of customers active in a quarter, the share
  with no valid order in the 120 days after that quarter ends. A quarter can only be
  measured if it ends on or before 2011-08-11, so the last measurable quarter is
  **Q2 2011** (ending 2011-06-30).
- **Churn drivers analysis:** uses only traits known within the customer's first 90
  days (the feature window): basket size, number of distinct products, country, and
  whether they had a cancellation. This keeps the model from using information from
  the future (leakage). The 90-day feature window is separate from the 120-day churn
  window.

---

## 7. Known limitations

- Most customers are wholesale buyers (businesses buying gift stock), so behavior
  differs from typical shoppers.
- 91% of known customers are in the UK; country comparisons outside the UK are small.
- Only about 2 years of data, so long-term retention (2+ years) can't be measured.
- Some product codes have more than one description; the most common one is
  used. Two shares, each with its own basis:
  - **Headline: 12.7%** = 600 of 4,739 product codes on `dim_product` scope
    lines (valid sale or cancellation lines, `is_product_code` = TRUE) have 2+
    different descriptions (analysis/05 §9i).
  - **23.0%** = 1,207 of 5,242 product codes across all raw lines, including
    zero-price adjustment notes (both sheets, no duplicate removal, all line
    types) (analysis/05 §9ii; matches `docs/data-profile-raw.md`).
  - The two differ because the second counts free-text notes on stock
    adjustments, which the dimension does not use.

---

## Change log

| Date | Change | Reason |
|---|---|---|
| 2026-11-08 | Initial definitions | Written from raw data profile, before any analysis |
| 2026-11-08 | Churn window 90 → 120 days; last measurable quarter set to Q2 2011 | Step 3b gap check: 90 days covered 76.6% of returns, below the 80% rule; 120 days covered 83.2%. Quarter cutoff corrected (Q3 2011 ends after the follow-up cutoff). No churn results had been looked at. |
- **2026-11-08: Funnel eligibility now excludes the December 2009 cohort.**
  Found while building dim_customer: the funnel rule only checked the 2011-06-09 cutoff,
  so 952 Dec 2009 customers were eligible. Because data starts in Dec 2009, many of them
  were existing customers seen for the first time, which would inflate 1st -> 2nd order
  conversion and shorten time to second order. Same reasoning as the cohort exclusion
  (section 4). Changed before any funnel results were calculated.
- **2026-11-09: Product scope set by Option B (`dim_product`).**
  Fixing `is_product_code` so a missing description no longer makes it NULL moved
  4,242 lines from NULL to TRUE (analysis/05 §1) and put 352 zero-price,
  no-customer, no-description codes into `dim_product` (§2). Shay chose Option B:
  `dim_product` holds only codes on valid sale lines or cancellation lines, with
  `is_product_code` = TRUE on both sides. That left 4,739 rows after dropping the
  352 and 18 described codes (§8a). Also changed: codes are upper-cased; the
  description-based gift voucher rule was added to section 1; the follow-up rule
  for the cancellations fact table is in section 1a; the description-variety
  share in section 7 is now 12.7% (headline) and 23.0% (all raw lines). Revenue
  is unchanged (§10a). Made before any retention, funnel, or churn results.
- **2026-12-02: Customer keys -1 and -2 defined; customer measures use `customer_key > 0`
  (Issue 003, Decisions 2 and 3).** -1 = no customer ID recorded (was defined here only as
  "Unknown customer"). -2 = customer with cancellations only (ID not in dim_customer), one row added to `dim_customer` with country 'Unknown'
  by `etl/09` for 87 cancellation lines (23 IDs). Customer measures use `customer_key > 0`,
  because `customer_key <> -1` would count the -2 row. Two order figures are named and
  recorded for the first time: `total_orders` (39,520) and `known_customer_orders` (36,598).
  Reason: the gold tables need a precise customer rule before any customer measure is built.
  No retention, funnel or churn result was changed.
