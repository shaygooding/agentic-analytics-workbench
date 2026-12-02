# Gold reconciliation (Issue 003)

**Run date:** 2026-12-02
**Database:** `data/duckdb/revenue.duckdb` (local, not committed)
**Library versions:** DuckDB 2.0.0, pandas 2.3.3, Python 3.12.10
**Scripts, in run order:** `etl/06_record_prebuild_counts.py`, `etl/07_build_dim_date.py`,
`etl/08_build_fact_sales.py`, `etl/09_add_dim_customer_minus2.py`, `etl/10_build_fact_cancellations.py`,
`etl/11_check_gold.py`
**Results:** `data/processed/results/prebuild_counts.csv` (etl/06), `data/processed/results/gold_checks.csv` (etl/11).
Both are git-ignored.

**Where each number comes from.** The check numbers and their values come from the `etl/11` run
(`gold_checks.csv` and its console log). The pre-build figures come from `etl/06` (console output and
`prebuild_counts.csv`). The table, row and date counts in sections 1 and 7 come from the console output of
`etl/07`, `etl/08`, `etl/09` and `etl/10`. A few figures are not `etl/11` checks. They come from read-only
queries run during this session, and section 8 names each one: the 135 days with no sales, the 83 and 82
multi-timestamp invoices, and the pair counts on fact_sales (992,039 and 992,042) and fact_cancellations (17,850).

**Rebuild warning.** `etl/09_add_dim_customer_minus2.py` must be re-run after any rerun of
`etl/04_build_dim_customer.py`. `sql/02` replaces `dim_customer`, which drops the -2 row. If the -2 row
is missing, the 87 cancellation lines stop matching `dim_customer`, and `etl/10` and `etl/11` stop with an error.

---

## Headline

- Gold agrees with the recorded figures exactly. Line counts, customer count and the three
  money totals all match, and the three money totals match to the penny with a difference of £0.00.
  Money is exact DECIMAL, so the gold totals carry no float noise.
- All 75 checks in `etl/11` PASS, with 0 FAIL. There are 20 report-only rows (INFO).
- Two order figures are recorded here for the first time: `total_orders` = 39,520 and
  `known_customer_orders` = 36,598. Both are confirmed by `etl/06` and by gold.
- This shows gold agrees with the earlier builds of the same cleaning rules. It does not show
  that those cleaning rules are right.

---

## 1. Grain, columns, types and keys

| Table | Grain (one row = ...) | Key | Rows | Columns and types |
|---|---|---|---:|---|
| `fact_sales` | one product line on one valid sale invoice | `sales_line_id` (BIGINT) | 1,003,343 | `sales_line_id` BIGINT; `invoice` VARCHAR; `product_key` VARCHAR; `stock_code_raw` VARCHAR; `customer_key` INTEGER; `customer_id` INTEGER; `date_key` DATE; `invoice_ts` TIMESTAMP; `quantity` INTEGER; `price` DECIMAL(18,3); `line_amount` DECIMAL(18,3) |
| `fact_cancellations` | one product line on one cancellation (C) invoice | `cancellation_line_id` (BIGINT) | 17,914 | `cancellation_line_id` BIGINT; `invoice` VARCHAR; `product_key` VARCHAR; `stock_code_raw` VARCHAR; `customer_key` INTEGER; `customer_id` INTEGER; `date_key` DATE; `invoice_ts` TIMESTAMP; `quantity` INTEGER; `price` DECIMAL(18,3); `line_amount` DECIMAL(18,3) (negative as recorded) |
| `dim_date` | one calendar day | `date_key` (DATE) | 739 | `date_key` DATE; `year_number` INTEGER; `month_number` INTEGER; `month_start` DATE; `is_partial_month` BOOLEAN |
| `dim_customer` (existing, plus one row) | one customer, plus -1 and -2 rows | `customer_key` (INTEGER) | 5,854 | Unchanged original columns; the -2 row was added by `etl/09` |
| `dim_product` (existing) | one product code | `product_key` | 4,739 | Unchanged |

**Keys to dimensions.** `fact_sales.product_key` and `fact_cancellations.product_key` join to `dim_product.product_key`.
`fact_sales.customer_key` and `fact_cancellations.customer_key` join to `dim_customer.customer_key`.
Both facts' `date_key` joins to `dim_date.date_key`. `invoice_ts` is kept on both facts.

**Several-lines note.** One product can appear on several lines of the same invoice. Issue 003 line 149 quotes
992,039 distinct (`invoice`, product code) pairs for `fact_sales`. Our read-only query on `fact_sales` gives 992,039 with
upper-cased codes and 992,042 with raw codes (section 8). The difference of 3 is case variants of one code. This is not
an `etl/11` check: check 1c tests the 8-column silver tuples, not pairs. For `fact_cancellations`, issue 003 line 154 quotes
17,850 distinct pairs for 17,914 lines, and the read-only query agrees.
`sales_line_id` and `cancellation_line_id` are ROW_NUMBER values over the eight silver columns that define a unique line:
`invoice`, `stock_code_raw`, `description`, `quantity`, `invoice_ts`, `price`, `customer_id`, `country`.
The 8-column tuple is unique, so each line ID is unique.

**Multi-timestamp invoices.** Issue 003 line 163 says 83 invoices have more than one `invoice_ts`. Our read-only query
on silver gives 83 across all silver lines. Of those, 82 are on valid sale lines (the ones in `fact_sales`).
See Open questions.

**`dim_date`.** Generated as a continuous range from 2009-12-01 to 2011-12-09. It is not built from the
distinct fact dates, because 135 days have no sales rows (read-only query on gold this session; not an `etl/11` check).
`is_partial_month` is TRUE for the 9 days of December 2011 (metric-definitions.md section 4).

**Customer key meanings (Decision 2).**

| Key | Meaning | Where it appears |
|---|---|---|
| -1 | No customer ID recorded on the line | Both facts; `dim_customer` (country 'Unknown') |
| -2 | Customer with cancellations only (ID not in dim_customer): the ID is on a cancellation line but on no valid sale line | `fact_cancellations`; one row in `dim_customer` (country 'Unknown') |
| > 0 | A known customer | Both facts; `dim_customer` |

Customer measures use `customer_key > 0`. The -1 and -2 rows are never counted as customers.

---

## 2. Recorded vs gold vs silver

### Money: exact DECIMAL (Decision 6)

| Figure | Target (issue 003 lines 184-186) | Gold, DECIMAL, rounded to the penny | Difference (gold) | Gold, unrounded | Silver, DOUBLE, penny-rounded (secondary) | Difference (silver) |
|---|---:|---:|---:|---:|---:|---:|
| Gross revenue (£) | 19,644,510.34 | 19,644,510.34 | 0.00 | 19,644,510.340 | 19,644,510.34 | 0.00 |
| Cancelled revenue (£) | 716,425.97 | 716,425.97 | 0.00 | 716,425.970 | 716,425.97 | 0.00 |
| Net revenue (£) | 18,928,084.37 | 18,928,084.37 | 0.00 | 18,928,084.370 | 18,928,084.37 | 0.00 |

Source: `etl/11` checks 4d-4f (gold rounded), 4g-4i (gold unrounded), 4j-4l (silver penny-rounded).

Gold totals are INNER JOINed to all three dimensions before summing. Cancelled revenue is
`-SUM(line_amount)` over `fact_cancellations`. Check 4c confirms every cancellation amount is negative (0 positive amounts).

Silver's DOUBLE sums are not exact, so their unrounded values can differ in the last digits from run to run.
Only the penny-rounded silver values are compared. The pass or fail decision is made on gold DECIMAL.

### Counts and other figures

| Figure | Target | Gold (after INNER JOIN) | Difference | Silver (live, `etl/06` / `etl/11`) | Difference | Status |
|---|---:|---:|---:|---:|---:|---|
| Valid sale lines (`fact_sales` rows) | 1,003,343 | 1,003,343 | 0 | 1,003,343 | 0 | PASS |
| Product cancellation lines (`fact_cancellations` rows) | 17,914 | 17,914 | 0 | 17,914 | 0 | PASS |
| Known customers (`customer_key > 0`) | 5,852 | 5,852 | 0 | 5,852 | 0 | PASS |
| `total_orders` (FIRST RECORDED HERE) | 39,520 (`etl/06` figure) | 39,520 | 0 | 39,520 | 0 | PASS; not a match test |
| `known_customer_orders` (FIRST RECORDED HERE) | 36,598 (`etl/06` figure) | 36,598 | 0 | 36,598 | 0 | PASS; not a match test |

Sources: gold `etl/11` checks 4a, 4b, 4t, 4m, 4n; silver `etl/06` (its own run output). The "Silver" column is the
silver figure from `etl/06`.

**Order figures.** `total_orders` = distinct non-C invoices on valid sale lines, all customer keys (including -1).
`known_customer_orders` = the same, only where `customer_key > 0`. Both are "first recorded here". Neither may be
called just "orders" in any document. Retention and churn use `known_customer_orders`.

**Bridge (gold).** `known_customer_orders` 36,598 + invoices with no customer ID 2,922 = `total_orders` 39,520
(`etl/11` checks 4o, 4p). No invoice mixes -1 and known keys (check 4q = 0).

**Cross-check.** `SUM(dim_customer.order_count)` over `customer_key > 0` = 36,598, equal to gold
`known_customer_orders` (checks 4r, 4s). The gap is 0, so nothing needs explaining.

**Customer filter (Section 4a of the issue).** Customers with `customer_key > 0` = 5,852. A filter of
`customer_key <> -1` gives 5,853 (checks 4u, 4v, 4w). The difference of 1 is the -2 row. This is why every customer
measure uses `customer_key > 0`.

**Result: no non-zero difference** on any figure in this table, so no difference needs explaining.

---

## 3. Grain, key-match and join results

Output of `etl/11` checks 1-3:

| Check | Result |
|---|---|
| fact_sales line IDs unique (1a, 1b); 8-column silver tuples = rows (1c) | 1,003,343 = 1,003,343 = 1,003,343 |
| fact_cancellations line IDs unique (1d, 1e); 8-column tuples = rows (1f) | 17,914 = 17,914 = 17,914 |
| dim_date rows, distinct, gap-free days (1g-1i) | 739 = 739 = 739 |
| Rows flagged `is_partial_month` (1j) | 9 |
| fact_sales product_key not in dim_product (2a) | 0 |
| fact_cancellations product_key not in dim_product (2b) | 0 |
| date_key not in dim_date, both facts (2c) | 0 |
| fact_sales customer_key = -1 (2d) | 226,760 |
| fact_sales £ on customer_key = -1 lines, signed (2e) | 2,575,195.57 (reported only) |
| fact_sales customer_key not -1 and not in dim_customer (2f) | 0 |
| fact_cancellations customer_key = -1 (2g) | 328 |
| fact_cancellations customer_key = -2 (2h) | 87 |
| Distinct customer IDs on the -2 lines (2i) | 23 (count only; IDs are not listed) |
| Combined -1 and -2 lines (2j) | 415 |
| Combined £ on -1 and -2 lines, |line_amount| (2k) | 7,878.67 |
| fact_cancellations customer_key not -1/-2 and not in dim_customer (2l) | 0 |
| raw customer_id agrees with customer_key on both facts (2m) | 0 mismatches |
| fact_sales rows after LEFT JOIN to all three dimensions (3a) | 1,003,343 (= before) |
| fact_cancellations rows after LEFT JOIN (3b) | 17,914 (= before) |
| dim_customer rows and distinct keys (3c, 3d) | 5,854 = 5,854 |
| dim_product rows and distinct keys (3e, 3f) | 4,739 = 4,739 |
| dim_date distinct keys (3g) | 739 |

**The -2 row.** Added by `etl/09_add_dim_customer_minus2.py` (sql/06) as one row: key -2, country 'Unknown'
(the same value as the -1 row, sql/02:86), and all other columns NULL ("not observed", not zero). Its meaning,
customer with cancellations only (ID not in dim_customer), is written in the docs. It is not stored in a label
column (issue 003, Decision 7a, lines 53-54).

**etl/09 proof.** Output of `etl/09`: the first run added the -2 row, and a repeat run leaves one -2 row. The
original-row hash (MD5 over every row except key -2, in key order) is the same before and after, so the 5,853
original rows are unchanged.

```
Run 1: Before: rows 5,853; -2 rows 0; original-row hash cab92c5488155f1732ea2f37e8830e75
Run 1: After:  rows 5,854; -2 rows 1; original-row hash cab92c5488155f1732ea2f37e8830e75
Run 2: Before: rows 5,854; -2 rows 1; original-row hash cab92c5488155f1732ea2f37e8830e75
Run 2: After:  rows 5,854; -2 rows 1; original-row hash cab92c5488155f1732ea2f37e8830e75
```

**Line-level key for -1 on fact_sales.** 226,760 lines (all valid sale lines with no customer ID). Decision 2.

---

## 4. C-line accounting

Source: `etl/11` checks 5a-5j, and `etl/06`.

- All C lines in silver: 19,104.
- Product C lines in `fact_cancellations`: 17,914.
- Non-product C lines, excluded (Decision 1): 1,190, and £746,371.78 (sum of |line_amount|, silver, penny-rounded).
- Accounting: 17,914 + 1,190 = 19,104 (check 5d).
- C lines in `fact_sales`: 0 (check 5a).

**Net revenue excludes the non-product C lines.** They carry more money (£746,371.78) than the product cancellations
(£716,425.97). The exclusion follows the existing definition in metric-definitions.md, section 2. Readers may be
surprised by the size, so this is stated plainly here.

**Non-product C lines by code (codes and £ only; from `etl/11` checks 5j).**

| Code | Lines | £ (absolute line amount) |
|---|---:|---:|
| M | 534 | 423,299.71 |
| AMAZONFEE | 33 | 241,988.30 |
| BANK CHARGES | 66 | 36,001.49 |
| POST | 228 | 15,252.01 |
| D | 168 | 13,277.52 |
| CRUK | 16 | 7,933.43 |
| S | 98 | 6,127.96 |
| ADJUST | 31 | 2,062.69 |
| C2 | 7 | 290.00 |
| GIFT_0001_80 | 1 | 69.56 |
| PADS | 1 | 36.60 |
| TEST001 | 4 | 22.50 |
| DOT | 3 | 10.01 |
| **Total** | **1,190** | **746,371.78** |

The lines sum to 1,190 (check 5i).

**Silver row bridge (checks 5f-5h).** Valid sale lines 1,003,343 + product C lines 17,914 + excluded sale lines 10,583
+ non-product C lines 1,190 + bad-debt lines 6 = silver total 1,033,036.

---

## 5. Dec 2009 cohort

- `dim_customer.is_cohort_excluded` is TRUE for the December 2009 cohort (sql/02_dim_customer.sql:58-60).
  `is_funnel_eligible` also excludes these customers (sql/02:64-65). The reason is left-censoring: the data starts
  that month (metric-definitions.md:102-104).
- Check 6a: 952 fact_sales customers have `is_cohort_excluded` = TRUE. Check 6b: 952 `dim_customer` rows have the flag.
  Both match the expected 952 (model-reconciliation.md:25).
- No new column was added to either fact. Facts keep their lines (real revenue); measures filter through `customer_key`.

---

## 6. Option B, option (a), and the 352 + 18 codes

- **Option B** (`team/decisions.md`, 2026-11-09): `dim_product` holds codes on valid sale lines or product cancellation lines.
- **Option (a)**: facts load only valid sale lines and product cancellation lines, so every fact row matches `dim_product`.
- Checks (`etl/11` checks 7a-7g):

| Check | Result |
|---|---|
| Distinct product codes in silver (is_product_code, all lines) | 5,109 |
| Out-of-scope codes (not in dim_product) | 370 |
| Of those, no description on any line (the 352) | 352 |
| Of those, a description on some line (the 18) | 18 |
| Out-of-scope codes present in either fact | 0 |
| Distinct product_key across both facts = dim_product rows | 4,739 = 4,739 |
| Code bridge: 5,109 - 352 - 18 = 4,739 | 4,739 |

The 352 are the zero-price, no-customer, NULL-description codes from issue 001. The 18 described codes are dropped
under the same rule. Both facts contain 0 of the 370.

---

## 7. Money precision (Decision 6): the lossless-scale proof

Run by `etl/08_build_fact_sales.py`, step 1, before any table was built (output of that step, 2026-12-02):

```
 Scale s     Silver prices not exact at s (all rows)     Fact-line prices not exact at s
       0                                   1,023,277                             1,019,983
       1                                     963,245                               960,388
       2                                          18                                     0
       3                                           0                                     0
       4                                           0                                     0
       5                                           0                                     0
       6                                           0                                     0

Smallest lossless scale over all silver prices: 3
Scale written in sql/05: 3
Largest |line_amount| on fact lines (silver DOUBLE): 168,469.6
Digits needed: 9; precision written in sql/05: 18
```

- **Chosen: DECIMAL(18,3) for `price` and `line_amount`.** Decision 6 (issue 003 line 48) asks for exact DECIMAL with a
  lossless scale. The test for "exact" is a data-intake choice, not issue text: a price counts as exact if it is within
  1e-9 of its value rounded to the scale. The largest scale tried, 6, is also our choice. Scale 3 is the smallest scale
  at which every silver price passes that test. At scale 2, 18 silver prices would be rounded. All 18 are on lines
  that are not in either fact (the fact-line count at scale 2 is 0).
- **Precision 18** holds the largest |line_amount| (168,469.6, needs 9 digits).
- **Line-level check.** Each fact row matched to silver by line ID (`etl/08` step 3, `etl/10`, and `etl/11` checks 8a-8j):

| Fact | Rows matched | Prices not exact vs silver | Rows with a line_amount gap of 1e-6 or more | Largest line_amount gap (DECIMAL vs silver) |
|---|---:|---:|---:|---:|
| fact_sales | 1,003,343 | 0 | 0 | 9.095e-13 |
| fact_cancellations | 17,914 | 0 | 0 | 9.095e-13 |

- Silver prices not exact at scale 3, all silver rows: 0 (check 8b).

---

## 8. Trace table and run record

Every number in this document traces to a script section, a line of the issue doc, or a named read-only query. R1 = every number has a source.

| Number | Source |
|---|---|
| 1,003,343; 17,914; 19,104; 1,190; 10,583; 6; 1,033,036 | `etl/11` checks 1a, 1d, 5b-5h (silver live) |
| 19,644,510.34; 716,425.97; 18,928,084.37 (gold, exact DECIMAL) | `etl/11` checks 4d-4f |
| 19,644,510.34; 716,425.97; 18,928,084.37 (silver, DOUBLE, penny) | `etl/11` checks 4j-4l |
| Unrounded gold 19,644,510.340 etc. | `etl/11` checks 4g-4i |
| 39,520 total_orders; 36,598 known_customer_orders | `etl/11` checks 4m, 4n; `etl/06` |
| 2,922 no-ID invoices; 0 mixed; 0 multi-ID | `etl/11` checks 4o, 4q; `etl/06` |
| 36,598 SUM(order_count) | `etl/11` check 4r |
| 5,852 known customers; 5,853 with key <> -1 | `etl/11` checks 4t-4w |
| 5,854 dim_customer rows | `etl/09` output; `etl/11` check 3c |
| 226,760 (-1 sales) | `etl/11` check 2d |
| 328; 87; 23 IDs; 415; £7,878.67 | `etl/11` checks 2g-2k; `etl/10` output |
| 739 dim_date; 9 partial days | `etl/07` output; `etl/11` checks 1g-1j |
| 135 dates with no sales | Read-only query on gold (dim_date vs fact_sales), this session; not an `etl/11` check |
| 952 cohort customers | `etl/11` checks 6a, 6b |
| 5,109; 370; 352; 18; 4,739 | `etl/11` checks 7a-7g |
| Non-product C codes and £ | `etl/11` checks 5j |
| 83 multi-timestamp invoices (all silver) | Issue 003 line 163 quotes 83; read-only query on silver this session gives 83 |
| 82 multi-timestamp invoices (valid sale lines) | Read-only query on silver this session |
| 992,039 distinct pairs (fact_sales, upper-cased code) | Issue 003 line 149 quotes it; read-only query on fact_sales this session gives 992,039. Not an `etl/11` check |
| 992,042 distinct pairs (fact_sales, raw code) | Read-only query on fact_sales this session. Not an `etl/11` check |
| 17,850 distinct pairs (cancellations) | Issue 003 line 154 quotes it; read-only query on fact_cancellations this session |
| Scale 3; precision 18; proof table | `etl/08` step 1 output |

**Run record.** The six build and check scripts ran from the project folder in order, with DuckDB 2.0.0, pandas 2.3.3,
Python 3.12.10, on 2026-12-02. `etl/11` on the real database: 75 PASS, 0 FAIL, 20 INFO.

**Earlier full-chain run of etl/06.** Run after the build, before Decision 7b, `etl/06` gave 2 MISMATCH rows. Both came
from `dim_customer` state changed by `etl/09`: the row count is 5,854 (pre-build target 5,853), and the -2 row count is 1
(pre-build target 0). These were not data errors. `etl/06` is a pre-build check, so its targets describe the state
before `etl/09`. Decision 7b (Open questions 6) now makes `etl/06` exit early with exit code 0 once the -2 row or a gold table exists.

**Decision 7a update (real database, 2026-12-02).** One targeted statement: `UPDATE dim_customer SET country = 'Unknown'
WHERE customer_key = -2`. It changed 1 row. Before: 5,854 rows, one -2 row, country 'Customer with cancellations only'.
After: 5,854 rows, one -2 row, country 'Unknown'. The original-row hash (MD5 over rows with `customer_key <> -2`, the
method used by `etl/09`) was cab92c5488155f1732ea2f37e8830e75 before and after.

**Rebuild test on a copy (2026-12-02, Decision 7c).** A copy of the database was made in the session scratch folder,
the three gold tables were dropped in the copy only, and the scripts were run with `REVENUE_DB_PATH` pointing at the copy:
`etl/04` (5,853 rows, no -2 row), `etl/06` (33 MATCH, 0 MISMATCH, 4 INFO, exit 0), `etl/07` (739 rows, 9 partial days),
`etl/08` (scale proof passed; 1,003,343 rows; 0 prices not exact), `etl/09` (5,853 to 5,854 rows; original-row hash
unchanged; one -2 row with country 'Unknown'), `etl/10` (17,914 rows; 0 mismatches), `etl/11` (75 PASS, 0 FAIL, 20 INFO).
The copy was deleted afterwards. The real database was not changed by this test.

---

## Open questions

1. **Resolved (Decision 7a, 2026-12-02).** The -2 row stores country 'Unknown', the same as -1. There is no label column.
   Its meaning (customer with cancellations only) is in the docs.
2. **Multi-timestamp invoices: 83 or 82.** Issue 003 line 163 quotes 83. That count is across all silver lines.
   On valid sale lines (the `fact_sales` scope), it is 82. Which number belongs in the README is for Shay to decide.
3. **Distinct pairs on raw code vs upper-cased code.** Issue 003 line 149 quotes 992,039. Our read-only query on
   `fact_sales` gives 992,039 with upper-cased codes and 992,042 with raw codes. The issue does not say which convention
   it uses. Documented here; no change made.
4. **Partial-month count (9 days).** The expected 9 for December 2011 is derived (the data ends 2011-12-09), not quoted
   from the issue doc. The check is labelled as derived in `etl/07` and `etl/11`.
5. **Silver DOUBLE noise.** Silver's unrounded gross varies from run to run in the last digits. Only penny-rounded silver
   values are compared; the primary comparison uses gold DECIMAL.
6. **Resolved (Decision 7b, 2026-12-02).** `etl/06` now exits early with exit code 0 and the message "post-build state;
   pre-build targets don't apply" when the -2 row or a gold table exists. It writes no CSV in that case, so the saved
   pre-build CSV is left as it is. The README step 7 describes this.
7. **Scale 3 or scale 2 (for Shay).** Scale 3 is the smallest scale that passes the 1e-9 test for every silver price.
   At scale 2, 18 silver prices (all on lines outside both facts) fail the test, but the facts would still be exact at
   scale 2. Scale 3 was kept because it passes for every silver row. Whether to keep 3 is for Shay to decide.
