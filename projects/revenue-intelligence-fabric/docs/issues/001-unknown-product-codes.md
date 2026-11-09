# 352 Unknown-description codes in dim_product

**Status:** Closed in 72bee88 (2026-11-09). Not yet a GitHub issue.
**Created:** 2026-11-09
**Updated 2026-11-09:** evidence re-sourced to `analysis/05_check_unknown_products.py`; decision recorded (Option B).
**Updated 2026-11-09:** Option B implemented and re-run (`etl/05_build_dim_product.py`); `dim_product` has 4,739 rows (analysis/05 §8a); results added; not yet committed.
**Type:** Data-definition decision (not an analysis)
**Owner of the decision:** Shay

---

## Summary

A small fix to the product flag added 352 product codes to `dim_product`
(analysis/05 §2). All 352 have no valid sales and carry no money; 351 have
only NULL descriptions and 1 (22016) is an exception (§2). Shay chose
Option B: `dim_product` now holds only codes on valid sale lines or product
cancellation lines, and has 4,739 rows (§8a).

---

## Project folder and deliverables

- Project folder: `projects/revenue-intelligence-fabric/`
- Files changed by the decision (not by this issue):
  `sql/03_dim_product.sql`, `etl/05_build_dim_product.py`, and data notes in
  `docs/` (see Context; doc updates complete, writer step 7:
  `docs/metric-definitions.md`, `docs/silver-reconciliation.md`,
  `docs/model-reconciliation.md`).
- Read-only inputs: `data/raw/` (raw source), `bronze_online_retail` and
  `silver_transactions` in `data/duckdb/revenue.duckdb`.
- Cost log: `COST_LOG.md` (not yet present in this project folder; see
  Assumptions to confirm).

---

## Context

- Data notes: this project has no `DATA_NOTES.md`. Its data notes live in
  `docs/`: `data-profile-raw.md`, `data-quality-log.md`,
  `silver-reconciliation.md`, `metric-definitions.md`,
  `model-reconciliation.md`. There is no data dictionary file yet.
- Tables involved:
  - `silver_transactions` (built by `sql/01_clean_transactions.sql`). Flags
    used here: `is_product_code`, `invoice_type` (`'sale'`,
    `'cancellation'`, `'bad_debt'`), `is_valid_sale_line`.
  - `dim_product` (built by `sql/03_dim_product.sql`, run by
    `etl/05_build_dim_product.py`). Columns: `product_key`,
    `description`, `n_descriptions`, `valid_sale_lines`, `has_valid_sales`.
    `has_valid_sales` already exists (`valid_sale_lines > 0`).
- No fact table has been built yet. Only `sql/01` to `sql/03` exist.
- Skills that apply: `data-profiler` (data-intake, when updating data notes),
  `retro` (scribe, at close).
- Related issues: none.

---

## Root cause

1. The committed version of `is_product_code` in
   `sql/01_clean_transactions.sql` checked the description without
   `COALESCE`. When a line's `description` was NULL, the check gave NULL
   instead of TRUE.
2. `dim_product` only kept lines
   `WHERE is_product_code AND invoice_type IN ('sale','cancellation')`
   (`sql/03_dim_product.sql`, `product_lines` CTE, before Option B). A NULL
   flag fails that filter, so those lines were quietly left out.
3. The working-tree fix (uncommitted at analysis time; now in 72bee88) is
   `COALESCE(description, '') NOT LIKE 'Dotcomgiftshop Gift Voucher%'`.
   It moved 4,242 lines from NULL to TRUE (analysis/05 §1).
4. No line moved between TRUE and FALSE (§1). Upper-casing `stock_code`
   changed no line's flag.

So the 352 "new" codes are not new data. They were always in
`silver_transactions` but were hidden by a NULL flag.

---

## Evidence

Source: `analysis/05_check_unknown_products.py`, run 2026-11-09 by
data-intake against `data/duckdb/revenue.duckdb` (read-only). Section
numbers (§) below refer to that script's printed output. (The output has
no §3.)

### Line-level flag change, old to new (all lines in `silver_transactions`)

Source: analysis/05 §1. Rows in `silver_transactions`: 1,033,036; the
script's rebuild also gives 1,033,036 (match True).

| `is_product_code` old → new | Lines | Of those, NULL description |
|---|---:|---:|
| NULL → TRUE | 4,242 | 4,242 (all) |
| TRUE → TRUE | 1,022,980 | 0 |
| FALSE → FALSE | 5,814 | 33 |

New TRUE lines in the rebuild: 1,027,222, equal to the TRUE count in
`silver_transactions` (1,027,222).

### Distinct product codes (upper-cased `stock_code`) with flag TRUE

Source: analysis/05 §2.

| Version | Distinct codes |
|---|---:|
| Old (committed) | 4,757 |
| New (working tree) | 5,109 |
| Difference | +352 |

Of these: 352 newly TRUE, 0 dropped.

5,109 was the `dim_product` scope before Option B (sale or cancellation
lines with `is_product_code`; analysis/05 §8a and §10b).

### What the 352 codes look like

Source: analysis/05 §2 (and §8b for 22016).

- 351 of the 352 codes appear only on lines with a NULL description.
- The 1 exception is **22016**. Its only line with a description is the
  miskeyed gift voucher (invoice 562113). That line is flagged FALSE in both
  versions. 22016's other two lines have a NULL description and price 0.00.
  So among its product-flagged lines, 22016 has only NULL descriptions. The
  script prints its three lines as:

  | stock_code | invoice | description | quantity | price | invoice_type | old flag | new flag |
  |---|---|---|---:|---:|---|---|---|
  | 22016 | 496253 | NULL | 1 | 0.00 | sale | NULL | TRUE |
  | 22016 | 518495 | NULL | 10 | 0.00 | sale | NULL | TRUE |
  | 22016 | 562113 | Dotcomgiftshop Gift Voucher £100.00 | 1 | 83.33 | sale | FALSE | FALSE |

  §8b: 22016 has 0 valid sale lines and 0 product cancellation lines, so it
  is not in the Option B scope.

- After Option B (§7): `dim_product` has 4,739 rows and 0 "Unknown
  description" rows. None of the 352 codes are Unknown rows (in both 0; newly
  product but not Unknown 352; Unknown but not newly product 0). Separately,
  §8a ("Check: newly-product codes still in Option B scope (expected 0)": 0)
  shows that 0 of the 352 are present in the Option B scope.

### Raw-key note (before upper-casing)

Source: analysis/05 §4. On the raw key (`stock_code_raw`), TRUE codes go
from 4,927 (old) to 5,281 (new), a difference of +354. All 354 are newly
TRUE, 0 dropped, 353 are NULL-description-only, and 1 is an exception. The
upper-cased count is smaller (352) because some raw codes merge into
lower-case twins that were already TRUE. Which codes merge is not printed by
analysis/05.

### Five example lines

Source: first five old-NULL lines by raw stock code (analysis/05 §6). Some of
these codes, e.g. 10002 and 10080, already had product lines under the old
flag, so they are not among the 352.

`invoice_type` here was computed with the CASE logic in
`sql/01_clean_transactions.sql`. It is not a bronze column.

| stock_code | description | quantity | price | customer_id | invoice_type |
|---|---|---:|---:|---|---|
| 10002 | NULL | 180 | 0.00 | NULL | sale |
| 10002 | NULL | -3 | 0.00 | NULL | sale |
| 10080 | NULL | 90 | 0.00 | NULL | sale |
| 10080 | NULL | 170 | 0.00 | NULL | sale |
| 10109 | NULL | -4 | 0.00 | NULL | sale |

---

## Impact

Scope: the 4,242 lines that moved from NULL to TRUE. Source: analysis/05 §5.

- All 4,242 have `invoice_type` = `sale`.
- 0 have price above 0, and 0 have a `customer_id`.
- 0 of the 4,242 are valid sale lines. Their total `line_amount` is 0.00.
- Quantity: 2,633 lines below 0, 0 equal to 0, 1,609 above 0. Minimum
  -9,600, median -4, maximum 9,600.
- An earlier figure (303 / 56) could not be reproduced by any basis in
  analysis/05 and was dropped.
- **Revenue is not affected.** Gross, cancelled, and net revenue only use
  valid sale lines and product cancellation lines; none of these lines carry
  any money. Confirmed before/after in Results below (§10a).
- **Product counts would have been inflated by 352 if the codes were kept**
  and a measure counted every `dim_product` row (5,109 instead of 4,757
  product codes; §2).

---

## Options

Both options are described neutrally. Option B was chosen (see Decision).

### Option A: Keep the 352 codes, marked as "no valid sales"

What changes in code: nothing in `sql/03_dim_product.sql`. The
`has_valid_sales` column already exists, and these codes already have
`valid_sale_lines = 0`, so they already show `has_valid_sales = false`.
`etl/05_build_dim_product.py` should relabel its "Codes only on cancellations
(no valid sales)" check, because the false group now also holds codes seen
only on zero-price sale lines.

1. **dim_product row count:** 5,109 (analysis/05 §8a, old scope).
2. **Power BI product measures:** any distinct product count, "products sold"
   measure, product slicer, or product list must filter on
   `has_valid_sales = true` (or on fact rows), or it will show 352 extra
   codes, all named "Unknown description".
3. **Docs:** data notes and `metric-definitions.md` explain what
   `has_valid_sales` means, why some products have none, and the 22016 case.
   A data dictionary entry for `dim_product` (no dictionary exists yet)
   would list the flag.

### Option B: Product = a code used on a valid sale line or a product cancellation line

What changes in code: the `product_lines` filter in
`sql/03_dim_product.sql` changes from "any sale or cancellation line with a
product code" to "valid sale lines, plus cancellation lines with a product
code". The grain comment at the top of the file changes to match.

1. **dim_product row count:** 4,739 (re-run, analysis/05 §8a; matches the
   `etl/05` run output). Bridge from the old scope: 5,109 − 352 − 18 = 4,739
   (§8a). The 18 are codes that have a description but appear only on
   zero-price, no-customer stock-adjustment lines (e.g. "damages",
   "given away"), so Option B drops them too; see §8c for the full list.
   4,757 is the old flag's TRUE code count (§2), not the Option B count.
2. **Power BI product measures:** a distinct product count over
   `dim_product` matches "products with real activity" without a filter.
   Slicers and product lists do not show the 352 Unknown codes.
3. **Orphan risk:** the 4,242 lines (and any other non-valid sale lines on
   dropped codes) have no matching row in `dim_product`. No fact table
   exists yet, so nothing breaks today. When the fact table is built, it must
   do one of two things, stated in writing: (a) only load valid sale lines and
   product cancellation lines, so these lines never reach it; or (b) map
   unmatched codes to an "Unknown product" row, like the key -1 row in
   `dim_customer`. The existing coverage checks in
   `etl/05_build_dim_product.py` (valid sale lines and product cancellation
   lines with no dim match, both expected 0) must still pass; both return 0
   (see Results).
4. **Docs:** `metric-definitions.md` change log records the new definition
   of a product, with the date and reason. Data notes record the 352 codes,
   the 18 described codes, and 22016 as excluded, and why.

---

## Results (after Option B)

Sources: analysis/05 §7, §10a, §10b (run 2026-11-09, read-only), and the
`etl/05_build_dim_product.py` run output (2026-11-09).

### Revenue and lines, before vs after (analysis/05 §10a)

Before = OLD flag (HEAD); after = NEW flag (working tree). Revenue totals
use valid sale lines and product cancellation lines from
`silver_transactions`; they do not read `dim_product`.

| Metric | Before (HEAD flag) | After (working-tree flag) |
|---|---:|---:|
| Valid sale lines (count) | 1,003,343 | 1,003,343 |
| Product cancellation lines (count) | 17,914 | 17,914 |
| Gross revenue, valid sale lines (£) | 19,644,510.34 | 19,644,510.34 |
| Cancelled revenue, product cancellation lines (£) | 716,425.97 | 716,425.97 |
| Net revenue = gross minus cancelled (£) | 18,928,084.37 | 18,928,084.37 |

All five are identical. §10a also checks the "after" values against
`silver_transactions` directly: True for sale lines, cancellation lines,
gross, and cancelled.

### Product-code scope, before vs after (analysis/05 §10b)

| Metric (distinct codes) | Before (HEAD flag) | After (working-tree flag) |
|---|---:|---:|
| Sale or cancellation lines, pre-Option-B rule (old dim scope) | 4,757 | 5,109 |
| Option B rule: valid sale or cancellation lines (new dim scope) | 4,739 | 4,739 |
| `dim_product` rows in the database | not stored | 4,739 |

§10b: `dim_product` rows in the database match the Option B scope: True.

### dim_product checks (etl/05 run output, 2026-11-09)

| Check | Result |
|---|---:|
| Dim rows | 4,739 |
| Distinct keys | 4,739 |
| Valid sale lines with no dim match | 0 |
| Product cancellation lines with no dim match | 0 |
| Codes with Unknown description | 0 |
| Codes only on cancellations (no valid sales) | 14 |
| Code groups differing only by case (expected 0) | 0 |

Rows equal distinct keys, so there is one row per `product_key`.

### Cross-check with analysis/05 §7

`dim_product` has 4,739 rows and 0 "Unknown description" rows (§7). None of
the 352 newly-product codes are Unknown rows (in both 0; newly product but
not Unknown 352). 0 of the 352 are present in the Option B scope (§8a:
"Check: newly-product codes still in Option B scope (expected 0)": 0).

---

## Decision

**Decided:** 2026-11-09, by Shay (approved in session).

**Chosen:** Option B. `dim_product` = distinct uppercase codes appearing on valid sale lines OR cancellation lines (the lines the fact tables will hold).

**Reason:** Under A, `has_valid_sales = false` would mix two meanings (cancellation-only real products vs. zero-price junk adjustment codes).
Note 2026-11-09: the 'real products' wording in the original reason is stronger than the evidence. The 14 codes appear only on product-code cancellation lines (no valid sale lines); has_valid_sales = false. See etl/05_build_dim_product.py run output ("Codes only on cancellations (no valid sales) 14").

**Rejected:** Option A (keep the 352 codes with `has_valid_sales = false`).

**18 described codes:** Shay confirmed (2026-11-09) that the 18 described codes Option B drops (analysis/05 §8c) stay dropped; this applies the scope rule as written, not a new rule.

**Status:** Implemented 2026-11-09 (`sql/03_dim_product.sql`, `etl/05_build_dim_product.py`); committed in 72bee88.

**Log:** `team/decisions.md`, entry dated 2026-11-09.

---

## Side items (separate from the decision)

These were found during the check. They are not part of the decision above.

- [x] `etl/05_build_dim_product.py`: the "codes that differ only by case"
      check always returns 0, because `stock_code` is upper-cased in
      `sql/01_clean_transactions.sql`. Done: `etl/05` now asserts it is 0
      with an "expected 0" guard ("Code groups differing only by case 0
      expected 0", etl/05 run output 2026-11-09). Owner: data-intake.
- [x] `.gitignore`: Confirmed covered: .gitignore lines 46 (data/raw/) and 48 (data/duckdb/); line 33 also covers data/processed/ once created. No action.
- [x] `docs/metric-definitions.md` describes gift vouchers only by the
      `gift_0001_*` pattern. Add the description-based rule that catches
      22016 (invoice 562113). Owner: writer. Done: `docs/metric-definitions.md`
      lines 34-37 ("Gift vouchers by description", 22016 on invoice 562113).
- [x] `docs/metric-definitions.md`: add the confirmed `dim_product` scope
      rule under `dim_product` (product = code on a valid sale line or a
      cancellation line where `is_product_code = TRUE`; non-product codes
      excluded on both sides). Owner: writer. Done: `docs/metric-definitions.md`
      lines 39-47 (section 1a, "Scope rule").

---

## Follow-ups (deferred)

Deferred by Shay on 2026-11-09. These are not blocking issue 001.

- [ ] Wrap over-long lines and add a blank line before `## dim_product` in
      docs/silver-reconciliation.md and docs/model-reconciliation.md.
      Owner: writer.
- [ ] analysis/04_check_case_codes.py: replace the TEMP TABLE with CTEs
      (analysis-script convention). Owner: data-intake.
- [ ] Scripts print free-text descriptions that can contain staff first names (public UCI source). Console only; never commit console output. Carry the same point into the README limitations later. Owner: writer (README); decided by Shay 2026-11-09: no masking before this commit.
- [ ] rai full read of description tables for staff names before the README
      is public. Owner: rai.

---

## Workstreams and handoffs (after Shay decides)

1. **lead — coordination.** Confirms the decision is written above, tracks
   each handoff, keeps all changes inside the project folder, and asks Shay
   before any commit.
2. **data-intake — implement.** Makes the code change for the chosen option
   (Option B only changes `sql/03_dim_product.sql`; both options touch
   `etl/05_build_dim_product.py` labels). Re-runs `etl/03_build_silver.py`
   and `etl/05_build_dim_product.py`. Updates the data notes in `docs/`
   following `data-profiler`. Fixes the case-check side item. Hands the
   re-run output and doc changes to reviewer.
3. **rai — privacy/fairness check before commit (step 8)**, per CLAUDE.md §2
   step 6 and team/rai/policy.md: free-text descriptions printed by
   analysis/05 (e.g. a staff first name in §8c), scratch output location,
   limitations for the README. Hands findings to reviewer.
4. **reviewer — verify.** Checks every acceptance criterion below against
   pasted query output and marks each pass or fail. Failed items go back to
   data-intake.
5. **git — commit on Shay's go-ahead.** Commits
   `sql/01_clean_transactions.sql` and the follow-up changes only after Shay
   says yes in that session.
6. **scribe — log.** Records the decision in `team/decisions.md`, and runs `retro` when the
   issue closes. Per `team/decisions.md`, Shay approved in session and the
   decision was written directly to `decisions.md`; there is no inbox file.

Not included: statistician, modeler, viz. No analysis, model, or chart is
needed. (writer updated `metric-definitions.md` in step 7.)

---

## Acceptance criteria

- [x] Shay's decision (A or B) is written in the Decision section above.
- [x] `dim_product` row count matches the chosen option (A: 5,109; B: the
      re-run count, with any gap from 4,757 explained). Query output is pasted
      into this issue. Evidence: 4,739 rows (etl/05 run; analysis/05 §7,
      §8a, §10b); bridge 5,109 − 352 − 18 = 4,739 (§8a); 4,757 is the old
      flag's TRUE code count (§2). See Results.
- [x] `dim_product` has one row per `product_key` (distinct keys = rows).
      Query output is pasted. Evidence: Dim rows 4,739 = Distinct keys 4,739
      (etl/05 run output).
- [x] No valid sale line and no product cancellation line lacks a
      `dim_product` match (both checks in `etl/05_build_dim_product.py`
      return 0). Query output is pasted. Evidence: both 0 (etl/05 run
      output).
- [x] For Option B: the planned fact-table rule for unmatched lines is
      written in the data notes. Evidence: `docs/metric-definitions.md`
      lines 48-49 and `docs/model-reconciliation.md` lines 88-89 (future
      cancellations fact table uses the same `is_product_code = TRUE`
      filter, so every row joins to `dim_product`; option (a) above).
- [x] Gross, cancelled, and net revenue totals are the same before and after
      the change. Before and after values are pasted. Evidence: analysis/05
      §10a, all identical (see Results).
- [x] Data notes in `docs/` state the product definition, the 352 codes, the
      root cause, and the 22016 case. Evidence: product definition
      `docs/metric-definitions.md` lines 39-47 and
      `docs/model-reconciliation.md` lines 42-45; 352 codes
      `docs/model-reconciliation.md` lines 61 and 83,
      `docs/metric-definitions.md` lines 180-185; root cause
      `docs/silver-reconciliation.md` lines 65-69 and 79;
      22016 case `docs/silver-reconciliation.md` lines 46-52,
      `docs/metric-definitions.md` lines 34-37.
- [x] `metric-definitions.md` change log has a dated entry for the change.
      Evidence: `docs/metric-definitions.md` lines 179-189 ("2026-11-09:
      Product scope set by Option B").
- [x] Each side item is closed, or split into its own issue with a link here.
      Evidence: all four side items ticked above (Side items section).
- [x] rai has no 🔴 findings. Evidence: rai 2026-11-09: 🟡 ×2, 🟢 ×1, no 🔴
      (team/rai/audit-trail.md lines 7-9).
- [x] Reviewer has marked every criterion pass or fail. Evidence: Reviewer
      final recheck 2026-11-09: all pass; verdict Ready to share.

---

## Assumptions to confirm

- **Option B count:** resolved. The re-run gives 4,739 (analysis/05 §8a),
  not the earlier 4,757 estimate; the gap is the 18 described codes (§8c).
- **Data notes location:** this issue treats the `docs/` files as the data
  notes, since the project has no `DATA_NOTES.md`. Confirm, or ask
  data-intake to create one.
- **Data dictionary:** none exists yet. Confirm whether one should be
  created as part of this work or later.
- **Power BI:** no Power BI measures exist yet in `powerbi/`. Measure names
  above are examples, not existing measures.
- **COST_LOG.md:** not present in this project folder. Confirm where cost is
  logged for this project.
