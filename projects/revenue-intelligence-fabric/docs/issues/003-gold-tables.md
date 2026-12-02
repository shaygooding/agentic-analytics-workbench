# Issue 003: Build the gold tables (fact_sales, fact_cancellations, dim_date), reconciled exactly to the recorded totals

**Status:** Built and reconciled; reviewer "Ready to share" 2026-12-02; rai
post-Decision-7 re-check 🟡 yellow, no red (2026-12-02); not yet committed.
**Record:** local issue file (`gh` is not installed).
**Branch:** `issue-003-gold-tables`, created from `feature/revenue-intelligence-fabric`.
Never main.
**Depends on:** `silver_transactions`, `dim_customer`, `dim_product` (built).
**Blocks:** Issue 002.

---

## Decision

Decided 2026-12-02, by Shay.

1. **Non-product C lines:** the 1,190 non-product C lines (£746,371.78) are excluded as a
   counted, listed exclusion. `docs/gold-reconciliation.md` states plainly that net
   revenue excludes them, and that these adjustments carry more money than the product
   cancellations (£716,425.97).
2. **Customer key:** -1 for the 328 cancellation lines with no customer ID. A -2
   "Customer with cancellations only" row is added to `dim_customer` for the 87 lines
   (23 IDs), appended without a rebuild, so `dim_customer` has 5,854 rows. The raw
   `customer_id` is kept on both facts.

   Narrowed by Decision 7a (2026-12-02): the -2 row stores 'Unknown' in country; no label column.
3. **Order count:** first recorded here. Two named figures are recorded, and both are
   reconciled:
   - `total_orders` = distinct non-C invoices on valid sale lines, all customer keys
     including -1.
   - `known_customer_orders` = the same, but only where `customer_key` > 0.
   The pre-build script (`etl/06`) must confirm which of these the live 39,520 is. The
   reviewer computed 39,520 as distinct invoices with valid sale lines, which suggests
   `total_orders`, but that is not confirmed. Retention and churn use
   `known_customer_orders`. Both are named clearly everywhere so later analysis does not
   mix them up.

   Note 2026-12-02 (reviewer's read-only count on `silver_transactions WHERE
   is_valid_sale_line`; Shay's decision text above is unchanged): expected
   `total_orders` = 39,520 and `known_customer_orders` = 36,598 (`customer_id` NOT NULL).
   2,922 invoices have no customer ID on any line; no invoice mixes missing and known IDs
   or has two customers; 36,598 + 2,922 = 39,520. `SUM(dim_customer.order_count)` over
   keys > 0 = 36,598. These are expected values; `etl/06` confirms them.
4. **Grain:** the note wording is approved as written.
5. **Branch:** `issue-003-gold-tables`, created from `feature/revenue-intelligence-fabric`.

Decided 2026-12-02 (later the same day), by Shay.

6. **Exact money:** money in `fact_sales`, `fact_cancellations` and `etl/11` uses exact DECIMAL, not floating point. `price` and `line_amount` are stored with enough decimal places that no individual line is rounded (data-intake confirms the scale is lossless against silver). Only totals are rounded, to the penny, for comparison. Gold totals must equal £19,644,510.34 / £716,425.97 / £18,928,084.37 exactly.

Decided 2026-12-02 (after the build), by Shay.

7. **Post-build clarifications:**
   - **7a.** The -2 row's `country` is 'Unknown', matching -1. No label column for now.
     The meaning "customer with cancellations only" lives in the docs.
   - **7b.** `etl/06` exits early (exit 0) with the message "post-build state; pre-build
     targets don't apply" when the gold build has already run.
   - **7c.** The "clean run" criterion covers the gold steps only (`etl/06–11`). A rebuild
     from raw needs analysis/00, which this issue forbids. A `dim_customer` rebuild test
     (`etl/04`, then `etl/06–11`) is run on a copy of the database, not the real one, and
     its result is recorded.
   - **7d.** The `gold_checks` criterion reads: "every check row is PASS; INFO rows are
     reported only". Check P1 (exactly one -2 row) is listed in the `etl/11` checks.

---

## Goal
Shay asked to "build gold tables, reconciled to the locked revenue totals." Build exactly
three new tables in the local DuckDB database: `fact_sales`, `fact_cancellations` and
`dim_date`, each with a stated grain. Join them to the existing `dim_customer` and
`dim_product`. Prove, after the joins, that line counts, revenue and customer count equal
the recorded figures exactly (counts equal; money equal after rounding to the penny).
Record two order counts (`total_orders`, `known_customer_orders`) for the first time.
Account for every cancellation ("C") line, and handle the Dec 2009 cohort and the 352
codes from issue 001 as already decided. This is descriptive data engineering; it makes
no causal claims.

## Project folder and deliverables
- Project folder: `projects/revenue-intelligence-fabric/` (exists; no new folder, no rename).
- Database: `data/duckdb/revenue.duckdb` (not committed).
- New SQL (proposed names): `sql/04_dim_date.sql`, `sql/05_fact_sales.sql`,
  `sql/06_dim_customer_add_cancellations_only.sql` (appends the -2 row only),
  `sql/07_fact_cancellations.sql`.
- New scripts (proposed), in run order:
  1. `etl/06_record_prebuild_counts.py` (read-only; records `total_orders`,
     `known_customer_orders`, the customer-key counts and the C-line breakdown; if the
     gold build has already run, exits early with exit 0 and the message "post-build
     state; pre-build targets don't apply", Decision 7b).
  2. `etl/07_build_dim_date.py` (runs `sql/04`).
  3. `etl/08_build_fact_sales.py` (runs `sql/05`).
  4. `etl/09_add_dim_customer_minus2.py` (runs `sql/06`; appends the -2 row to
     `dim_customer`, with `country` 'Unknown' like -1 and no label column; its meaning,
     a customer with cancellations only, is described in the docs (Decision 7a); must run
     BEFORE the `fact_cancellations` build so the 87 lines have a row to match).
  5. `etl/10_build_fact_cancellations.py` (runs `sql/07`).
  6. `etl/11_check_gold.py` (all checks; read-only; asserts on any FAIL).
- **Why the -2 row has its own script:** `etl/04_build_dim_customer.py` uses
  `CREATE OR REPLACE TABLE` (sql/02:7), so any rebuild of `dim_customer` drops the -2 row.
  After any rerun of `etl/04`, `etl/09_add_dim_customer_minus2.py` must be re-run
  (then `etl/10` and `etl/11`), or the 87 cancellation lines stop matching
  `dim_customer`. The README rebuild steps and `docs/gold-reconciliation.md` must both
  say this.
- Results: `data/processed/results/gold_checks.csv` (not committed): one row per check,
  with actual, expected, difference (exact DECIMAL for gold money), PASS/FAIL; for the
  secondary live-silver comparison, the penny-rounded DOUBLE silver value is also shown.
- `docs/gold-reconciliation.md` (committed): see "Reconciliation doc contents".
- README (updated during the build, once the scripts exist; data-intake): gold tables
  moved to "What is built"; `etl/06` to `etl/11` added to the rebuild steps in run order,
  with `etl/09_add_dim_customer_minus2.py` as its own step and the note that it must be
  re-run after any rerun of `etl/04`.
- Cost log: `COST_LOG.md`. Figures and report: none.
- Read-only inputs: `data/raw/*`, `silver_transactions`, `dim_product`. `dim_customer` is
  read-only apart from the one -2 row appended by `etl/09_add_dim_customer_minus2.py`
  (Decision 2).

## Context
- Data notes live in `docs/` (no `DATA_NOTES.md`). Silver columns: `sql/01` lines 33–86.
- `dim_customer` (`sql/02_dim_customer.sql`, run by `etl/04_build_dim_customer.py`): key
  `customer_key` (= `customer_id`; -1 = Unknown, defined for valid sale lines with no ID,
  sql/02:3–4, 82–87); one row per customer with at least one valid sale line, plus the
  Unknown row; 5,853 rows before this issue, 5,854 after (Decision 2).
- `dim_product` (`sql/03_dim_product.sql`, run by `etl/05_build_dim_product.py`): key
  `product_key` (= upper-cased `stock_code`); Option B scope; 4,739 rows.
- Skills/standards: `data-profiler` (data-intake), `retro` (scribe); retro rules R1–R3
  (`team/retros/weekend-1.md`:84–101).
- Related issues: 001 (closed), 002 (decided; waits on this issue).

## Agreed definitions
Agreed by Shay:
- Exactly three new tables: `fact_sales`, `fact_cancellations`, `dim_date`.
- Each has a stated grain. Both facts join to `dim_customer`, `dim_product` and `dim_date`.
- Gold matches the recorded figures exactly; any difference is explained in the doc.
- Cancellations are kept separate from sales: product C lines go to `fact_cancellations`;
  non-product C lines are excluded and reported (Decision 1).
- Every number traces to its source (R1).
- Work on branch `issue-003-gold-tables`; reviewer checks before any commit; Shay approves
  every commit and every push; git never pushes on its own.
- **Customer measures use `customer_key > 0`.** This replaces the written filter
  `customer_key <> -1` (sql/02:82–83), which would count the new -2 row as a customer. It
  matches Shay's `known_customer_orders` definition (Decision 3). Key meanings: -1 = no
  customer ID recorded; -2 = customer with cancellations only (Decision 2; stored with
  `country` 'Unknown' and no label column, so this meaning lives in the docs, Decision
  7a); > 0 = a known customer. `metric-definitions.md` (around lines 65–67) and `model-reconciliation.md`
  (around lines 10–11) are updated during the build to say this.

Stated decisions (forced by the data; evidence given; grain note approved, Decision 4):
- **Grain = one row per silver line, with a line ID.**
  - `fact_sales`: one row = one product line on one invoice (Shay's wording). Note: one
    product can appear on several lines of the same invoice. 1,003,343 lines but only
    992,039 distinct (`invoice`, `stock_code`) pairs; 10,941 pairs repeat over 22,245
    lines, up to 4 per pair, and the quantity differs in 10,825 of those groups.
    `sales_line_id` = ROW_NUMBER ordered over all 8 columns: `invoice`, `stock_code_raw`,
    `description`, `quantity`, `invoice_ts`, `price`, `customer_id`, `country`.
  - `fact_cancellations`: one row = one product line on one C invoice, same note (17,914
    lines, 17,850 distinct pairs; even (invoice, code, quantity, price) has 4 collisions).
    Key `cancellation_line_id`, built the same way. Not linked to `fact_sales`; no column
    supports that link.
  - Only the 8-column tuple is unique; the duplicate removal at sql/01:24–29 guarantees it.
  - `dim_date`: one row = one calendar date, key `date_key` (DATE). Generated as a
    continuous range from 2009-12-01 to 2011-12-09 (`data-quality-log.md`:9), never as the
    DISTINCT fact dates, because 135 days have no fact rows. Expected 739 rows (lead's
    arithmetic; the script confirms it). December 2011 flagged as partial
    (metric-definitions §4). Fact `date_key` = `CAST(invoice_ts AS DATE)`; both facts keep
    `invoice_ts`. Note: 83 invoices have more than one timestamp.
- **"Exactly" means:** counts equal (difference 0). Money in gold is exact DECIMAL
  (Decision 6), so gold sums are exact; only totals are rounded to the penny for
  comparison, and gold totals must equal £19,644,510.34 / £716,425.97 / £18,928,084.37
  exactly (difference £0.00). Unrounded float values are no longer the basis for any pass.
- **Silver and `etl/06` still use floating point.** Silver's `line_amount` is DOUBLE
  (sql/01:48, 61). The unrounded gross changes in the last digits from run to run (DuckDB
  adds floats in parallel, in varying order). It stays within about £0.00002 of the penny
  value, so penny rounding gives an exact match. `etl/06` (already committed) used DOUBLE
  sums with penny rounding; that is fine as a pre-build target check. The live-silver
  comparison in `etl/11` uses the same penny rounding and is reported as secondary.

  Note 2026-12-02 (evidence for the sentence above, which is unchanged): Reviewer
  read-only test, 2026-12-02: 4 distinct unrounded gross values in 8 runs.

Recorded figures (Shay calls them locked; the docs record them):

| Figure | Value | Source | Status |
|---|---:|---|---|
| Valid sale lines | 1,003,343 | silver-reconciliation.md:93 | match |
| Product cancellation lines | 17,914 | silver-reconciliation.md:94 | match |
| Gross revenue (£) | 19,644,510.34 | silver-reconciliation.md:95 | match |
| Cancelled revenue (£) | 716,425.97 | silver-reconciliation.md:96 | match |
| Net revenue (£) | 18,928,084.37 | silver-reconciliation.md:97 | match |
| Known customers (`customer_key > 0`) | 5,852 | model-reconciliation.md:16, 19 | match |
| `total_orders` (distinct non-C invoices on valid sale lines, all customer keys including -1) | expected 39,520 (reviewer's read-only count); `etl/06` confirms | none; definition only, metric-definitions.md:78 | **first recorded here** |
| `known_customer_orders` (same, `customer_key` > 0 only) | expected 36,598 (reviewer's read-only count); `etl/06` confirms | none | **first recorded here** |

Where the recorded figures come from: the five line and revenue figures were rebuilt from
bronze by analysis/05 (lines 44–49, 852–875) and cross-checked against silver (lines
879–890). The customer count is `etl/04` run output, built from silver. The two order
figures will be counted from silver by `etl/06`. So this issue shows gold agrees with
these earlier builds, not that the cleaning rules themselves are right. Retention and
churn use `known_customer_orders`; neither order figure may be called just "orders" in
any doc.

C lines (Decision 1):
- 19,104 C lines (silver-reconciliation.md:23): 17,914 product lines →
  `fact_cancellations`. 1,190 non-product lines (£746,371.78; M £423,299.71, AMAZONFEE
  £241,988.30, BANK CHARGES £36,001.49) are excluded and reported by code, per
  metric-definitions.md:76 and team/decisions.md:44. Net revenue excludes them, and they
  carry more money than the product cancellations (£716,425.97); the doc says so plainly.
- No C invoice is typed as a sale (sql/01:62–66, 83), so 0 C lines in `fact_sales`;
  checked anyway.
- Silver row bridge: 1,003,343 + 17,914 + 10,583 excluded sale lines + 1,190 + 6 bad-debt
  = 1,033,036.

Customer keys (Decision 2):
- `fact_sales`: `customer_id`, or -1 when NULL (226,760 lines, silver-reconciliation.md:35);
  0 non-null unmatched.
- `fact_cancellations`: 328 NULL-ID lines → -1; 87 lines (23 IDs) not in `dim_customer` →
  -2, one row appended to `dim_customer` without a rebuild (5,853 → 5,854 rows) by its
  own script, `etl/09_add_dim_customer_minus2.py`, before `fact_cancellations` is built.
  The row's `country` is 'Unknown', matching -1, and there is no label column; its meaning
  (a customer with cancellations only) is stated in the docs (Decision 7a). Re-run it
  after any rerun of `etl/04`.
- Together: 415 cancellation lines, £7,878.67. Raw `customer_id` is kept on both facts.

Dec 2009 cohort (existing flag; nothing new in gold):
- `dim_customer.is_cohort_excluded` is TRUE when `cohort_month` = 2009-12-01
  (sql/02_dim_customer.sql:58–60); `is_funnel_eligible` also excludes these customers
  (sql/02:64–65); 952 customers (model-reconciliation.md:25). Reason: left-censoring; the
  data starts that month (metric-definitions.md:102–104).
- The facts keep their lines (real revenue); retention and funnel measures filter through
  `customer_key`. The -1 and -2 rows have NULL flags, so customer measures use
  `customer_key > 0` (rule in Agreed definitions above). Today's written rule covers only
  -1: no-ID rows link to -1 and are excluded from customer metrics
  (metric-definitions.md:66–67).

Products, Option B and option (a) (no conflict):
- **Option B** (issue 001:212; team/decisions.md:36–37) sets the scope of `dim_product`:
  codes on valid sale lines or product cancellation lines.
- **Option (a)** (issue 001:231–232; ticked at :400–405) is the fact-loading rule: load
  only valid sale lines and product cancellation lines, so every fact row matches
  `dim_product`.
- The 352 codes (issue 001:1, 14; team/decisions.md:41; model-reconciliation.md:61) are
  out of scope (issue 001:138–139). Check: 0 of the 352 appear in either fact. The same
  check covers the 18 described codes (team/decisions.md:45). Code bridge: 5,109 − 352 −
  18 = 4,739 = distinct fact `product_key` = `dim_product` rows.

## Analysis requirements
- Pre-build (`etl/06`, read-only): record `total_orders` (expected 39,520) and
  `known_customer_orders` (expected 36,598); confirm the bridge `known_customer_orders` +
  2,922 invoices with no customer ID on any line = `total_orders`, with 0 invoices mixing
  missing and known IDs and 0 invoices with two customers; record the customer-key counts
  (328 / 87 / 23 IDs / £7,878.67) and the 1,190 C-line breakdown by code. Recompute; do
  not copy. After the gold build has run, `etl/06` exits early (exit 0) with "post-build
  state; pre-build targets don't apply" (Decision 7b).
- Build order: `dim_date` (`etl/07`), then `fact_sales` (`etl/08`), then append the -2 row
  to `dim_customer` (`etl/09`), then `fact_cancellations` (`etl/10`), then the checks
  (`etl/11`). `etl/09` writes only the one -2 row and does not touch the 5,853 original
  rows; running it twice must not add a second -2 row. Facts carry
  the line ID, `invoice`, `product_key`, `stock_code_raw`, `customer_key`, `customer_id`,
  `date_key`, `invoice_ts`, `quantity`, `price` (DECIMAL), `line_amount` (DECIMAL, =
  `quantity` × `price`; negative as recorded on cancellations). Final names confirmed by
  data-intake.
- DECIMAL scale (Decision 6): data-intake picks a precision and scale for `price` and
  `line_amount` that loses nothing against silver, and proves it: for every fact row, the
  DECIMAL `price` cast back to DOUBLE equals silver's `price`, and the count of rows where
  it does not is 0. The chosen scale and the check result go in
  `docs/gold-reconciliation.md`. If no scale is lossless, data-intake stops and lead asks
  Shay.
- `etl/11_check_gold.py`, each check written to `gold_checks.csv`:
  1. Grain: line ID unique AND distinct 8-column tuples = row count, for each fact;
     `dim_date` has 739 unique, gap-free dates.
  2. Keys match: unmatched product and date keys = 0; customer keys per Decision 2, with
     counts and £.
  3. Joins add no rows: row count after LEFT JOIN to all three dimensions = row count
     before; each dimension has distinct keys = rows (`dim_customer` 5,854).
  4. Reconciliation on joined data: totals computed from each fact INNER JOINed to all
     three dimensions, as DECIMAL sums. Primary: each DECIMAL total, rounded to the penny,
     equals its target exactly (£19,644,510.34 / £716,425.97 / £18,928,084.37; difference
     £0.00). Secondary, still reported: against live silver (DOUBLE, penny-rounded).
     `price` and `line_amount` are confirmed to be DECIMAL types, and the lossless-scale
     check (0 rows differ from silver) is repeated. INFO only (shown, not pass/fail):
     per-row max |DECIMAL line_amount − silver DOUBLE line_amount| is reported for
     information (expected below 1e-6). `total_orders` and `known_customer_orders` from
     gold each equal the `etl/06` figure (difference 0), labelled "first recorded here".
     Bridge: `known_customer_orders` + 2,922 no-ID invoices = `total_orders`. Cross-check:
     `SUM(dim_customer.order_count)` over keys > 0 vs `known_customer_orders` (expected
     36,598 both); any gap explained.
  4a. Customer filter: known customers counted with `customer_key > 0` = 5,852; the -2 row
     (and the -1 row) is not counted; a count using `customer_key <> -1` is printed beside
     it to show the difference of 1.
  5. C-line accounting and the silver row bridge.
  6. Dec 2009: 952 fact customers join to `is_cohort_excluded` = TRUE.
  7. Option B: 0 of the 352 (and 0 of the 18) codes in either fact; code bridge = 4,739.
  P1. Exactly one -2 row in `dim_customer` (Decision 7d), with `country` 'Unknown'
     (Decision 7a).

## Reconciliation doc contents (`docs/gold-reconciliation.md`)
1. Grain, columns, types and keys of each table, with the several-lines note and the 83
   multi-timestamp invoices.
2. Recorded vs gold (after joins) vs silver: exact DECIMAL gold totals and their
   differences; silver's penny-rounded DOUBLE values for the secondary comparison; the
   DECIMAL precision and scale chosen and the lossless-scale check result;
   `total_orders` and `known_customer_orders` marked "first recorded here", with which one
   equals 39,520 and the `SUM(dim_customer.order_count)` cross-check; any non-zero
   difference explained.
3. Grain, key-match and join results; -1 / -2 counts and £; the -2 row appended by
   `etl/09_add_dim_customer_minus2.py`, with the note that it must be re-run after any
   rerun of `etl/04`, or the 87 cancellation lines stop matching `dim_customer`.
4. C-line accounting: 1,190 lines and £746,371.78 by code; a plain statement that net
   revenue excludes them and that they carry more money than the product cancellations;
   the silver row bridge.
5. Dec 2009 cohort: the flag, citations and the check.
6. Option B and option (a), the 352 + 18 codes, and the check.
7. R1 trace table: every number → script section or doc file:line.
8. Run date, DuckDB version, and the script behind each number.

## Workstreams and handoffs
1. **lead: coordination.** Tracks handoffs; keeps files in the project folder; logs
   `COST_LOG.md`; asks Shay before every commit and push.
2. **git: branch.** Creates `issue-003-gold-tables` from
   `feature/revenue-intelligence-fabric` with Shay's OK. Never main.
3. **data-intake: pre-build counts.** Writes and runs `etl/06` (read-only). Hands
   `total_orders`, `known_customer_orders` (and which equals 39,520) and the other counts
   to lead and reviewer. After the gold build, `etl/06` exits early (exit 0) with
   "post-build state; pre-build targets don't apply" (Decision 7b).
4. **data-intake: build and check.** Follows `data-profiler`. Writes `sql/04–07` and
   `etl/07–11` and runs them in order: `etl/07` (dim_date), `etl/08` (fact_sales),
   `etl/09` (-2 row), `etl/10` (fact_cancellations), `etl/11` (checks). Saves
   `gold_checks.csv`; writes `docs/gold-reconciliation.md` from pasted output; updates the
   README rebuild steps (with `etl/09` as its own step and the re-run-after-`etl/04`
   note). Updates `metric-definitions.md` (around lines 65–67) and
   `model-reconciliation.md` (around lines 10–11) to define -1 (no customer ID recorded),
   -2 (customer with cancellations only) and the `customer_key > 0` rule for customer
   measures; the change log in `metric-definitions.md` records it. Adds a short handoff
   note to this issue file when done. Hands to rai, reviewer, and issue 002 (counts,
   columns, types, keys).
5. **rai: responsible-use check.** No data file tracked; no free-text descriptions (the
   C-line list shows codes only) and no customer IDs in docs (the 23 IDs are counted, not
   listed). Hands findings to reviewer.
6. **reviewer: independent check before any commit.** Re-runs `etl/11` itself (read-only),
   compares with data-intake's output, adds its own query for the joined totals, and marks
   each criterion pass/fail with the R1 table. Nothing is staged until the verdict is
   "Ready to share".
7. **git: commit on Shay's approval.** Message body from this issue's Decision and Results
   sections (R2), checked by reviewer. Stops before push; Shay approves and does every push.
8. **scribe: log.** Records the Decision section and the two first-recorded order figures
   in `team/decisions.md` after approval; updates `team/now.md`; runs `retro`.

Not included: statistician, modeler, viz, writer.

## Acceptance criteria
Process
- [x] Work is on `issue-003-gold-tables`, created from `feature/revenue-intelligence-fabric`
      (not main).
- [x] reviewer re-ran `etl/11` independently and gave its verdict and R1 table before any
      commit.
- [ ] Every commit and push was approved by Shay in session; git pushed nothing on its own.
      (pending: the gold-table commit still needs Shay's approval; no push yet)
- [x] `analysis/00_profile_raw.py` is not run in this issue (team/now.md:11;
      README.md:110–120).
- [x] All new files are inside the project folder; `data/raw/`, `silver_transactions`
      (1,033,036) and `dim_product` (4,739) are unchanged; `dim_customer` = 5,853 original
      rows unchanged + one -2 row (5,854 rows), added only by
      `etl/09_add_dim_customer_minus2.py`, which ran before `etl/10` (fact_cancellations);
      running `etl/09` a second time leaves exactly one -2 row.

Tables, grain, keys
- [x] Exactly three new tables; each grain documented, with the several-lines note.
- [x] Each fact: line ID unique AND distinct 8-column tuples = row count (1,003,343;
      17,914).
- [x] `dim_date`: 739 continuous dates, 2009-12-01 to 2011-12-09, no gaps or duplicates;
      both facts keep `invoice_ts`.
- [x] Unmatched product and date keys = 0; `fact_sales`: 226,760 on -1, 0 other
      unmatched; `fact_cancellations`: 328 on -1 and 87 on -2 (£7,878.67 in total), counts
      reported; raw `customer_id` on both facts.
- [x] No extra rows from joins: each fact's row count is unchanged after LEFT JOIN to all
      three dimensions.

Reconciliation (computed after INNER JOIN to all three dimensions)
- [x] Line counts equal 1,003,343 and 17,914 (difference 0).
- [x] `price` and `line_amount` are DECIMAL in both facts (not DOUBLE); the lossless-scale
      check passes (0 fact rows whose `price` differs from silver).
- [x] Gross, cancelled and net, summed as DECIMAL and rounded to the penny, equal
      £19,644,510.34 / £716,425.97 / £18,928,084.37 exactly (difference £0.00); the
      live-silver comparison is also reported.
- [x] Known customers counted with `customer_key > 0` = 5,852 (difference 0); the -2 row
      is not counted.
- [x] `total_orders` and `known_customer_orders` from gold each equal the `etl/06` figure
      (difference 0; expected 39,520 and 36,598); both are labelled "first recorded
      here", not a match; the bridge `known_customer_orders` + 2,922 no-ID invoices =
      `total_orders` holds; `SUM(dim_customer.order_count)` over keys > 0 equals
      `known_customer_orders`, or any gap is explained.
- [x] Neither order figure is called just "orders" in any doc.
- [x] Primary comparison is against the cited constants; the live-silver comparison is also
      reported; in `gold_checks.csv`, every check row is PASS; INFO rows are reported only
      (Decision 7d); the table appears in the doc.

Cancellations, cohort, products
- [x] 0 C lines in `fact_sales`; all 19,104 C lines accounted for: 17,914 in the fact +
      1,190 excluded (£746,371.78), listed by code; the doc states that net revenue
      excludes them and that they carry more money than the product cancellations; the
      silver bridge sums to 1,033,036.
- [x] Dec 2009: no new fact column; 952 fact customers join to `is_cohort_excluded` = TRUE;
      sql/02:58–60 and :64–65 cited.
- [x] Option B / option (a): 0 of the 352 codes (and 0 of the 18) in either fact; code
      bridge 5,109 − 352 − 18 = 4,739.

Docs and review
- [x] `docs/gold-reconciliation.md` covers sections 1–8; every number has a source (R1).
- [x] README lists `etl/06` to `etl/11` in run order, with
      `etl/09_add_dim_customer_minus2.py` as its own step, and says it must be re-run
      after any rerun of `etl/04` (or the 87 cancellation lines stop matching).
- [x] A clean run of the gold steps only (`etl/06–11`) completes without errors (Decision
      7c). A rebuild from raw is not tested, because it needs analysis/00, which this
      issue forbids. A `dim_customer` rebuild test (`etl/04`, then `etl/06–11`) is run on
      a copy of the database, not the real one, and its result is recorded.
- [x] `docs/gold-reconciliation.md` carries the same re-run note for `etl/09`.
- [x] `metric-definitions.md` and `model-reconciliation.md` define -1 (no customer ID
      recorded), -2 (customer with cancellations only) and the `customer_key > 0` rule;
      the `metric-definitions.md` change log has a dated entry for it.
- [x] `git check-ignore` confirms the CSV and DuckDB files are ignored.
- [x] rai has no red findings; reviewer has marked every criterion.
      (rai post-Decision-7 re-check, 2026-12-02: 🟡 yellow, no red)
- [x] Each workstream's handoff note (what it produced and where it saved it) exists in this
      issue file.

## Assumptions to confirm
- Table, column and script names are proposals; data-intake confirms the final names.
- 739 `dim_date` rows is lead's arithmetic until the script confirms it.

## Risks and unknowns
- The recorded figures come from earlier builds of the same cleaning rules (bronze rebuild
  in analysis/05, cross-checked against silver), so a match shows gold agrees with them,
  not that the cleaning rules are right.
- Non-product C lines carry more money (£746,371.78) than product cancellations
  (£716,425.97). Excluding them follows an existing definition, but readers may be
  surprised; the doc states it plainly.
- Money precision: gold uses exact DECIMAL (Decision 6), so the gold totals carry no float
  noise. The remaining risk is a scale that loses digits on some line; the lossless-scale
  check catches it, and data-intake stops if it fails. Silver and `etl/06` still use
  DOUBLE, whose last digits vary between runs; they are compared only after penny rounding.
- Order figures: the reviewer's read-only count gives `total_orders` = 39,520 and
  `known_customer_orders` = 36,598; `etl/06` confirms both before the build.
- Any existing or future customer measure written with `customer_key <> -1` would count the
  -2 row. Mitigation: the `> 0` rule in the docs and check 4a in `etl/11`.
- A later rerun of `etl/04` silently drops the -2 row (sql/02:7 replaces the table); the 87
  cancellation lines then stop matching. Mitigation: `etl/09` re-run note in the README and
  `docs/gold-reconciliation.md`; `etl/11` fails loudly on unmatched customer keys.
- 83 multi-timestamp invoices: any later "order date" measure needs a rule (out of scope).
- Fabric trial ends ~2027-01-07; delay here shrinks issue 002's window.

## Out of scope
- Any other table; rebuilding silver, `dim_customer` (only the -2 row is appended, by
  `etl/09`) or `dim_product`.
- Linking cancellations to sales; an order-date rule.
- Running analysis/00; Parquet, Fabric, Power BI (issue 002); DAX; retention, funnel, churn.

---

## Handoff notes

Each note is recorded as the agent reported it.

### lead: coordination (2026-12-02)
Reported by lead.
- Scoped the issue; drafts reviewed by reviewer.
- Saved the approved issue (2026-12-02).
- Applied the reviewer's doc fixes and Decision 6.
- Added these handoff notes and the draft Results.
- Finalized the Results after the reviewer's "Ready to share" verdict (2026-12-02); Q2 and
  Q7 remain open for Shay.

### git: branch and commits (2026-12-02)
Reported by git.
- Created `issue-003-gold-tables` from `feature/revenue-intelligence-fabric` at 880224c,
  with Shay's OK.
- Commits so far, each approved by Shay, staging named files only; no push:
  - fdfe258: the issue file.
  - 0e8ed8d: `etl/06`.
  - d8abe8b: the issue file with Decision 6.
  - f33b12b: `team/decisions.md`.

### scribe: log (2026-12-02)
Reported by scribe.
- Added the 2026-12-02 "exact money in gold tables (DECIMAL)" entry to
  `team/decisions.md`, committed in f33b12b.
- Pending until the issue closes: Decisions 1–5 and the order-figure definitions in
  `team/decisions.md`, and the retro.

### data-intake: build and check (2026-12-02)
Reported by data-intake.
- `sql/04–07` and `etl/07–11` written and run in order.
- Outputs:
  - `dim_date`: 739 rows.
  - `fact_sales`: 1,003,343 rows; money columns DECIMAL(18,3).
  - `dim_customer` -2 row: one row; `etl/09` run twice; hash of the original rows
    unchanged.
  - `fact_cancellations`: 17,914 rows; money columns DECIMAL(18,3).
  - `data/processed/results/gold_checks.csv` (ignored file): 75 PASS, 0 FAIL, 20 INFO.
- Decision 6 proof: the smallest lossless scale over all silver prices is 3. At scale 2,
  18 non-fact prices are inexact. Precision 18 covers the largest |`line_amount`|
  (168,469.6).
- Gold money: 19,644,510.340 / 716,425.970 / 18,928,084.370 (gross / cancelled / net),
  exactly.
- Orders: `total_orders` 39,520 and `known_customer_orders` 36,598, confirmed by gold and
  `etl/06`. Bridge: 36,598 + 2,922 = 39,520.
- Docs updated: `README.md`, `docs/metric-definitions.md`, `docs/model-reconciliation.md`,
  `docs/gold-reconciliation.md`.
- Decision 7 work (2026-12-02):
  - 7a: one-row UPDATE on the real database set the -2 row's `country` to 'Unknown';
    original-row md5 `cab92c5488155f1732ea2f37e8830e75` unchanged; 5,854 rows. `sql/06`
    now inserts 'Unknown' with an explicit column list.
  - 7b: `etl/06` exits early with "post-build state; pre-build targets don't apply" and
    writes no CSV.
  - 7c: rebuild test on a copy of the database (copy's gold tables dropped first):
    `etl/04`, then `etl/06` (33 MATCH), then `etl/07–11` (75 PASS). Copy deleted; real
    database untouched by the test.
  - 7d: `etl/11` 75 PASS / 0 FAIL / 20 INFO; INFO rows reported only.
  - Added a one-line `REVENUE_DB_PATH` override to `etl/04` and `etl/06–11` (default path
    unchanged; documented in the README, including that CSVs still write to the real
    results folder when it is set).
  - Re-derived the citations in `docs/gold-reconciliation.md` and rewrote it for the
    post-Decision-7 state.

### reviewer: independent check (2026-12-02)
Reported by reviewer.
- Re-ran `etl/11`: 75 PASS, 0 FAIL, 20 INFO.
- Own join query: same totals and counts as `etl/11`.
- Hash of the original `dim_customer` rows unchanged.
- Ran `sql/06` twice on a copy of the database: one -2 row.
- Final re-check after Decision 7 (2026-12-02): verdict **"Ready to share"**.
  - Re-ran `etl/11`: 75 PASS, 0 FAIL, 20 INFO.
  - Checked about 45 citations; all correct.
  - Re-ran and verified the 135 / 83 / 82 / 992,039 / 992,042 / 17,850 counts.
  - Not checked: the scale table, 168,469.6, and the copy-test results (the copy was
    deleted).
  - Called the `etl/04` `REVENUE_DB_PATH` edit "borderline in scope" (the issue rules out
    rebuilding `dim_customer`, not editing the script); judged dropping the copy's gold
    tables a reasonable reading of 7c.
  - Recommendations for Shay: Q2, report both 83 (all silver) and 82 (`fact_sales`), each
    with its scope; Q7, keep scale 3.

### rai: responsible-use check (2026-12-02)
Reported by rai.
- Verdict: 🟢 green. No red findings.
- 2026-12-02 re-check (post-Decision-7): 🟡 yellow. No red findings. Advisory wording
  notes only (net revenue scope label, -2 and -1 labels, bare "Orders" in the AOV row);
  Shay decides.

---

## Results

Final, after the reviewer's "Ready to share" verdict (2026-12-02). Figures below come from
the handoff notes above; the full tables and the R1 trace table are in
`docs/gold-reconciliation.md` (section 8, trace table and run record).

- **Tables built:** `dim_date` (739 rows), `fact_sales` (1,003,343 rows),
  `fact_cancellations` (17,914 rows). `dim_customer` gained one -2 row (a customer with
  cancellations only; stored with `country` 'Unknown' and no label column, Decision 7a),
  appended by `etl/09`; its original rows are unchanged (hash check by data-intake and
  reviewer).
- **Revenue ties out exactly (Decision 6):** with money stored as DECIMAL(18,3), gold gross
  £19,644,510.340, cancelled £716,425.970 and net £18,928,084.370 equal the recorded
  £19,644,510.34 / £716,425.97 / £18,928,084.37 with no difference. Scale 3 is the
  smallest that holds every silver price exactly (at scale 2, 18 prices on lines outside
  the facts would be inexact).
- **Orders, first recorded here:** `total_orders` = 39,520; `known_customer_orders` =
  36,598. Bridge: 36,598 + 2,922 invoices with no customer ID = 39,520. Retention and
  churn use `known_customer_orders`.
- **Checks:** `etl/11` gives 75 PASS, 0 FAIL, 20 INFO-only lines; the reviewer's
  independent re-run and own join query match.
- **Decision 7 outcomes:**
  - **7a:** a one-row UPDATE on the real database set the -2 row's `country` to 'Unknown'.
    The original-row md5 (`cab92c5488155f1732ea2f37e8830e75`) is unchanged and
    `dim_customer` has 5,854 rows (`docs/gold-reconciliation.md`, "Decision 7a update";
    `etl/11` check 3c). `sql/06` now inserts 'Unknown' with an explicit column list.
  - **7b:** `etl/06` exits early with "post-build state; pre-build targets don't apply"
    and writes no CSV (`docs/gold-reconciliation.md`, Open question 6).
  - **7c:** the rebuild test ran on a copy of the database: `etl/04`, then `etl/06`
    (33 MATCH), then `etl/07–11` (75 PASS) (`docs/gold-reconciliation.md`, "Rebuild test
    on a copy"). To return the copy to a pre-build state, data-intake dropped the copy's
    gold tables first; the reviewer judged this a reasonable reading of 7c. The copy was
    deleted, and the real database was untouched by the test.
  - **7d:** `etl/11` shows 75 PASS / 0 FAIL / 20 INFO. INFO rows are reported only
    (`docs/gold-reconciliation.md`, section 8, "Run record"). Check P1 is in `etl/11` and
    passes: the -2 row is (-2, 'Unknown', all other columns NULL) and `dim_customer` has
    5,854 rows (reviewer's final re-check, 2026-12-02: 75 PASS, 0 FAIL, 20 INFO, exit 0).
- **Upstream change (outside the planned file list):** a one-line `REVENUE_DB_PATH`
  environment-variable override was added to `etl/04` and `etl/06–11` so the copy test
  could run. The default path is unchanged, and the README documents the variable. With
  the variable set, CSVs still write to the real `data/processed/results/` folder; the
  README notes this. The reviewer called the `etl/04` edit "borderline in scope": the
  issue rules out rebuilding `dim_customer`, not editing the script.
- **Responsible use:** rai 🟢 green, no red findings, for the pre-Decision-7 state; the
  post-Decision-7 re-check (2026-12-02) is 🟡 yellow, no red findings, with advisory
  wording notes for Shay.
- **Docs updated:** `README.md`, `docs/metric-definitions.md`,
  `docs/model-reconciliation.md`, `docs/gold-reconciliation.md`.
- **Open for Shay (not blocking the verdict):**
  - **Q2, multi-timestamp invoices: 83 or 82.** 83 across all silver lines; 82 on valid
    sale lines, the `fact_sales` scope (`docs/gold-reconciliation.md`, Open question 2;
    read-only queries, R1 table). Reviewer's recommendation: report both, each with its
    scope: 83 (all silver) and 82 (`fact_sales`).
  - **Q7, scale 3 or scale 2.** Scale 3 is the smallest scale exact for every silver
    price; at scale 2, 18 prices on lines outside both facts would be inexact
    (`docs/gold-reconciliation.md`, section 7 and Open question 7). Reviewer's
    recommendation: keep scale 3.
