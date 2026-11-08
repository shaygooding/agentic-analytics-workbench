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

**Non-product codes excluded:** POST, DOT, M, m, C2, D, S, BANK CHARGES, ADJUST,
AMAZONFEE, PADS, CRUK, B, TEST001, and all gift vouchers (`gift_0001_*`).
**Kept as products:** `DCGS…` codes (real items sold on the dotcom shop).

A **valid order** is an invoice with at least one valid sale line.

**Cancellations** ("C" invoices) are kept in a separate table so cancelled revenue can
be reported, but they never count as orders.

**Missing Customer ID** rows [243,007 rows, 15.4% of revenue] stay in revenue totals
and link to an "Unknown customer" row (customer key = -1). They are excluded from
every customer-level metric.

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
  because they haven't had time.

---

## 6. Churn

> **Churn window: 90 days. PROVISIONAL**, to be confirmed in Step 3b by checking how long
> repeat customers usually wait between orders (inter-purchase gap). If 90 days is too
> short or too long, it changes here BEFORE any churn results are looked at.

- **Churned customer:** no valid order within 90 days after their most recent order,
  and at least 90 days of data exist after that order.
- **Active (censored) customer:** last order is within 90 days of the data end
  (2011-12-09). We can't tell yet whether they churned. In survival analysis (time-to-
  event modeling) these customers are censored, meaning their clock is still running.
- **Period churn rate (for the dashboard):** of customers active in a quarter, the share
  with no valid order in the 90 days after that quarter ends. Only quarters ending on
  or before 2011-09-10 can be measured.
- **Churn drivers analysis:** uses traits known at the customer's first order or within
  their first 90 days (basket size, number of distinct products, country, whether
  they had a cancellation), so the model doesn't use information from the future
  (leakage).

---

## 7. Known limitations

- Most customers are wholesale buyers (businesses buying gift stock), so behavior
  differs from typical shoppers.
- 91% of known customers are in the UK; country comparisons outside the UK are small.
- Only about 2 years of data, so long-term retention (2+ years) can't be measured.
- 23% of product codes have more than one description; the most common one is used.

---

## Change log

| Date | Change | Reason |
|---|---|---|
| 2026-11-08 | Initial definitions | Written from raw data profile, before any analysis |
