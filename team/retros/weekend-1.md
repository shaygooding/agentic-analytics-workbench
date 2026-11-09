# Retro: Weekend 1 (revenue-intelligence-fabric, issue 001)

**Date:** 2026-11-09
**Scope:** Steps 1–9 of issue 001 (step 9 is this retro) "352 Unknown-description codes in dim_product":
hypothesis test, issue scoping, Option B decision, dim_product rebuild, docs,
rai, review, commits `72bee88` (project) and `4fed952` (team log), plus
Commit A (redaction) and Commit B (issue closed).
**Status:** Rules R1–R3 in section 4 were approved by Shay on 2026-11-09 and
recorded in the agent files (reviewer.md, git.md, writer.md, scribe.md). The
"Not proposed as rules" items are not decided.

---

## 1. What went well (with evidence)

- **The hypothesis was tested, not assumed.** The reviewer confirmed the
  missing-COALESCE cause with queries, and also found the one exception
  (code 22016) instead of just confirming "352". Source: analysis/05 §2.
- **Revenue did not move.** Gross £19,644,510.34, cancelled £716,425.97 and
  net £18,928,084.37 are identical before and after (analysis/05 §10a,
  re-checked by the reviewer through `dim_product`).
- **Every doc number traces to a script.** analysis/05 was written so every
  figure in the issue and the docs cites a section. A re-run matched the
  saved output byte for byte (191 lines, 14,370 bytes).
- **The stop gates held.** "Valid sale lines must still be 1,003,343" and
  "is_valid_sale_line must include is_product_code" were checked before
  continuing, and both passed.
- **Reviewer catches before the commit:**
  - the 18 extra codes behind 4,739 vs the expected 4,757
  - the 12.7% vs 23% base mismatch
  - the wrong `.gitignore` line reference
  - stale comments and labels
  - the overclaimed "170" basis
- **Clean commits.** Files were staged by explicit path, team files went in
  a separate commit from project files, no data files were committed, and
  nothing went in without Shay's go-ahead.

## 2. What went wrong, and where it was caught

| # | Error | Where it came from | Caught by / when |
|---|---|---|---|
| 1 | "303 / 56" quantity split | Reviewer's first report (scratch script). It summed to 359, not 4,242 | Coordinator noticed the sum didn't match at issue drafting. analysis/05 §5 could not reproduce it on any basis, so it was dropped |
| 2 | "real products" for the 14 cancellation-only codes | The reason wording in the decision, then repeated by the writer in model-reconciliation | Writer flagged its own wording. The reviewer showed the evidence supports "cancellation-only", not "real". Shay replaced the wording |
| 3 | A quote attributed to Shay was edited after the fact | Writer's find-and-replace for #2 also changed Shay's quoted reason in decisions.md and issue 001 | Coordinator, on reading the writer's report. Restored, with a dated note below |
| 4 | Git agent's draft commit message inverted the story ("NULL flag hid 4,242 valid product lines") | Git agent wrote the "why" without reading the issue. Those lines are zero-price junk | Coordinator, before staging approval. The message was rewritten. The same agent also misstated the session's attribution model |
| 5 | "valid=19" vs the real 17 (code 22345) | data-intake retyped output into its report | data-intake flagged it. Coordinator checked the DB read-only (83+28+17+2 = 130). The reviewer confirmed it did not spread |
| 6 | ".gitignore lines 33 and 48" | **Coordinator's** summary. The git agent had reported line 46 for data/raw. Shay then quoted the summary | Reviewer's full pass: the only ❌ |
| 7 | Scribe reported file paths without `analysis-workbench/` (twice) | Scribe report text only. The edits were in the right files | Coordinator, by checking that the paths existed |
| 8 | Issue 001 line 27 stayed "in progress" one round too long | Lead noticed it but was told to leave it; nobody owned the follow-up | Reviewer's final re-read. Fixed in the quick-fix round |

**Error #4:** Correction 2026-11-09: the git agent runs on Sonnet, so its own reminder correctly said Sonnet. That part of this error was ours, not the agent's.

**Smaller items of the same kinds:**
- Option B's expected 4,757 was arithmetic (5,109 − 352), not a query. It
  missed the 18 codes.
- Shay's note cited "analysis/05 §2" for the 14 codes. That figure only
  appears in the etl/05 output.
- The analysis/04 and sql/01 comments first claimed the original "170"
  basis was recorded. It was reconstructed.

## 3. Pattern

Two kinds of error recur. Both slip past the agent that makes them, and
the reviewer or the coordinator catches them later.

1. **Numbers copied instead of read from script output.** This happened
   with 303/56, 19 vs 17, 4,757, the `.gitignore` line numbers and the §2
   citation. Each one came from a report, a summary or mental arithmetic,
   not from the saved output of a repo script. analysis/05 fixed this for
   the docs, but **reports, summaries and commit messages** still retyped
   numbers.
2. **Wording stronger than the evidence.** This happened with "real
   products", "hid valid product lines", "170 was counted on…" and "the
   352 all-NULL". The data supported a narrower claim each time.

A third, smaller pattern: **report text that doesn't match file state**
(paths, line numbers). The coordinator caught these by checking files, not
by trusting reports.

## 4. Rule changes for Weekend 2 (approved 2026-11-09)

Each rule is tied to one agent and can be checked yes or no.

**R1. reviewer: number-trace table on every pass.** Approved by Shay 2026-11-09.
- Before: the reviewer checks numbers "against script output" when asked.
- After: "Every pass ends with a table tracing each number and each factual claim to its source. A number with no source, or a claim stronger than its source, is a ❌."
- Check: the reviewer's report contains the trace table, with no blank source
  cells, and every factual claim is rated against its source.

**R2. git: no commit-message body without a source.** Approved by Shay 2026-11-09.
- Before: the git agent drafts the whole message.
- After: "git drafts the commit-message body from the issue's Decision and Results sections. The reviewer checks the message before the staging stop."
- Check: every number and causal claim in the commit body appears in the
  issue's Decision or Results text, and the reviewer has checked the message
  before the staging stop.

**R3. writer and scribe: never edit text quoted from any person.** Approved by Shay 2026-11-09.
- Before: no rule. A find-and-replace changed a quote.
- After: "Text quoted from any person is read-only. Corrections go in a dated note below it."
- Check: `git diff` shows no changed lines inside quotation marks from any
  person.

Not proposed as rules, but worth considering:
- **Coordinator habit.** Before giving Shay wording that contains a number
  or line reference, re-read it from tool output in that turn. Error #6
  was mine.
- **Make the number check a script.** R1 is a step done by hand that
  should become code: `scripts/` could grep numbers in changed .md files
  and look each one up in the saved analysis/05 output.

## 5. Cost and agent use

- `COST_LOG.md` was created after this weekend (projects/revenue-intelligence-fabric/COST_LOG.md). Weekend 1 usage was not recorded; logging starts from Weekend 2.
- 39 agent spawns this weekend (counted from the session: lead 8,
  data-intake 7, scribe 7, reviewer 5, writer 5, git 4, rai 2, modeler 1). Several were one-line edits that the
  coordinator ran as separate spawns: scribe path fixes, single citations,
  ticking boxes. Batching edits for the same owner per round would cut
  spawns without changing who owns what.
- **Cheaper models:** scribe (haiku) made only report-text slips; its edits
  were correct every time. data-intake (haiku) handled the SQL, the ETL and
  a 960-line check script well. Its one slip was retyping output (#5).
  Both held up.

## 6. Material for the README "How this was built" section

- **Pipeline:** raw CSV → bronze (DuckDB, local; the Fabric trial was
  blocked) → silver_transactions (overlap, dedupe, typing, flags) →
  dim_customer, dim_product. Each step reconciles to the step before it,
  and those checks are in `docs/*-reconciliation.md`.
- **Product definition:** a product is an upper-cased stock code seen on a
  valid sale line or a product cancellation line, with `is_product_code`
  applied on both sides. That gives 4,739 products (analysis/05 §8a).
  Stock-adjustment-only and NULL-description junk codes are excluded:
  352 + 18 codes, with £0 of revenue.
- **Every number is traceable.** Doc figures cite a section of
  `analysis/05_check_unknown_products.py` or an ETL run's output.
  Analysis scripts open the database read-only.
- **How decisions are made:** decisions are logged in `team/decisions.md`
  with the reason and the rejected option. Issue 001 holds the evidence,
  the options and the acceptance criteria.
- **Review gates:** an independent reviewer checks numbers and methods,
  and a responsible-AI (rai) check covers privacy and fairness, before
  anything is committed.
- **Limitations to state:**
  - 14 codes appear only on cancellations.
  - Descriptions are free text and can contain staff notes or names
    (public UCI source). Never commit console output.
  - `customer_id` is missing on 226,760 of 1,003,343 valid sale lines
    (22.6%). Missing means not observed, not zero.
  - Groups with fewer than about 10 customers should not be reported.
