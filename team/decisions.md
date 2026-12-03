# Team Decisions

Standing decisions every agent follows. Read before starting work.
New proposals go in `team/decisions/inbox/` and are merged by `scribe` after
Shay approves.

Format: date · decision · why · decided by

---

### 2026-11-02 · Initial operating model
**Decision:** The main session coordinates; specialists own their domains
(see `CLAUDE.md` § 1). Plans are approved by Shay before work starts. Only
`viz` makes final charts. `reviewer` and `rai` must clear anything before
it's shared. `git` never changes the repository without Shay's explicit
go-ahead.
**Why:** Clear ownership and review gates prevent the "eager intern" problem
and keep results credible.
**By:** Shay

### 2026-11-02 · Client data never goes to GitHub
**Decision:** Raw and processed data stay local (`.gitignore`). Reports and
charts must not contain customer personal data.
**Why:** Client trust and privacy.
**By:** Shay

Note 2026-11-09 (revenue-intelligence-fabric): Shay: "the dataset is public; data stays out of git for size, binary files (.abf), and reproducibility (rebuild from the download + scripts). Note the free-text staff-name finding as the one privacy reason." The rule still applies to client data in other projects.

### 2026-11-02 · Start-high model tiers, measure, then adjust
**Decision:** Opus for lead, statistician, modeler, reviewer; Sonnet for viz,
writer, rai, git; Haiku for data-intake and scribe. Log usage per project and
revisit after the first few projects.
**Why:** Quality first while testing; cost data decides any downgrade.
**By:** Shay

### 2026-11-09 · revenue-intelligence-fabric: dim_product holds only codes on sale or cancellation lines (Option B)
**Decision:** Option B. "dim_product = distinct uppercase codes appearing on valid sale lines OR cancellation lines (the lines the fact tables will hold)."
Status: implemented 2026-11-09 (`projects/revenue-intelligence-fabric/sql/03_dim_product.sql`, `projects/revenue-intelligence-fabric/etl/05_build_dim_product.py`); dim_product rebuilt to 4,739 rows; not yet committed.
**Why:** "Under A, has_valid_sales = false would mix two meanings (cancellation-only real products vs. zero-price junk adjustment codes)."
Note 2026-11-09: the 'real products' wording in the original reason is stronger than the evidence. The 14 codes appear only on product-code cancellation lines (no valid sale lines); has_valid_sales = false. See etl/05_build_dim_product.py run output ("Codes only on cancellations (no valid sales) 14").
**Rejected:** Option A (keep the 352 codes with `has_valid_sales = false`).
**Trigger:** Adding `COALESCE(description,'')` to `is_product_code` in `projects/revenue-intelligence-fabric/sql/01_clean_transactions.sql` surfaced 352 zero-price, no-customer, NULL-description codes in `dim_product`. Full issue: `projects/revenue-intelligence-fabric/docs/issues/001-unknown-product-codes.md`.
**Scope (confirmed by Shay, 2026-11-09):** "Cancellation lines = cancellation lines where is_product_code = TRUE. Non-product codes (postage, manual, discount, bank charges, etc.) are excluded from dim_product on both sales and cancellations."
**Follow-up rule:** the future cancellations fact table must use the same `is_product_code = TRUE` filter, so every row joins to `dim_product`.
**18 described codes dropped (confirmed by Shay, 2026-11-09):** The 18 codes with descriptions that Option B drops are dropped. They appear only on zero-price, no-customer stock-adjustment lines, so no fact row will reference them. This applies the scope rule as written; it is not a new rule.
**Logged:** Shay approved in session on 2026-11-09. Written directly to this file; no inbox file used.
**By:** Shay

### 2026-11-09 · revenue-intelligence-fabric: description-variety share reported on two bases
**Decision:** projects/revenue-intelligence-fabric/docs/metric-definitions.md §7 reports 12.7% (product codes with more than one description, counted on dim_product scope lines) as the headline, plus 23% counted on all raw lines including zero-price adjustment notes. Both must come from a repo script (projects/revenue-intelligence-fabric/analysis/05_check_unknown_products.py).
**Why:** The two bases measure different things; the dim only counts descriptions from valid sale and product cancellation lines.
**By:** Shay

### 2026-11-09 · revenue-intelligence-fabric: how data reaches Power BI (issue 002: Option D, notebook load)
**Decision:** "Issue 002 decision: Option D with a notebook load.
- Right after Step 3 (gold tables built and count-checked), run one Fabric pass: upload the Parquet files, load them with a PySpark notebook that sets column types explicitly, and let Fabric build a default semantic model. Dated screenshots; scribe logs evidence.
- The notebook lives in the repo as a reviewable .py file (agents write it, I run it in the browser). Any DAX written for the Fabric side copies the repo's DAX, so there's only one source of truth for measures.
- Option A (.pbip in the repo) is the main model, built without time pressure, and it's what the README describes in full.
- The Fabric side is a dated proof run, not maintained in step with A.
- README claim, once it runs: "Gold tables loaded into a Fabric Lakehouse with a PySpark notebook and modeled in Fabric on <date>; trial capacity, may no longer be live."
- Revisit C (keeping both in step) only if the D run takes under a day and time remains before 2026-12-14."
**Rejected:** A alone without the Fabric proof run, B (Fabric as the main model), C (both maintained in step; revisit only under the condition above).
**Why (per issue 002, not Shay's words):** the trial window ends ~2027-01-07; the job posting names Fabric; A is the rebuildable model.
**Status:** decided; work starts after Step 3. Issue: `projects/revenue-intelligence-fabric/docs/issues/002-power-bi-data-path.md`.
**Addendum:** Shay's five calls on open points (2026-11-09) are in issue 002, "Addendum 2026-11-09": README/resume wording, approved upload fallback, and the 2026-12-14 date governing only the C revisit.
**Logged:** Shay approved in session, 2026-11-09; written directly (no inbox file).
**By:** Shay

### 2026-12-02 · revenue-intelligence-fabric: exact money in gold tables (DECIMAL)
**Decision:** Money columns in gold tables (`fact_sales`, `fact_cancellations`) and the checks that reconcile them (`etl/11_check_gold.py`) use exact DECIMAL, not floating point.
`price` and `line_amount` are stored with enough decimal places that no individual line is rounded. Only totals are rounded, to the penny, for comparison.
**Why:** DuckDB adds DOUBLE values in parallel and in varying order. The unrounded gross changed in its last digits from run to run, with 4 different values over 8 runs (reviewer test, Issue 003). DECIMAL sums are exact and reproducible, so "matches exactly" is literally true.
**Applies to:** Issue 003 (`projects/revenue-intelligence-fabric/docs/issues/003-gold-tables.md`, Decision 6) and any future gold or reconciliation work.
**Logged:** Shay approved in session, 2026-12-02; written directly (no inbox file).
**By:** Shay

### 2026-12-02 · data-profiler: no example values for IDs or free text; blank cells count as missing
**Decision:** The data-profiler (data-intake) never prints example values for likely ID columns (every non-blank value unique, no row minimum); it prints "withheld (all values unique)". Hiding examples is the safe failure. It also never prints example values for free-text columns; it prints "withheld (free text)". Category values (low-cardinality columns that are not all-unique) and summary counts stay, because exact spellings are needed for filtering. Cells that are blank or whitespace-only (`strip() == ""`) count as missing, and the profiler reports how many were whitespace-only vs empty.
**Why:** The telco-churn demo (issue #6) was published to a public repo. Real `customerID` values and raw `TotalCharges` values leaked into a generated data dictionary, and rai flagged it as a 🔴 finding. Separately, `TotalCharges` showed "0 missing" when 11 cells were blank.
**Source:** telco-churn demo, issue #6; rai 🔴 finding; data-intake proposal `data-intake-profiler-no-id-examples` (inbox file merged and removed).
**Status:** Approved 2026-12-02. Skill changed 2026-12-02 (`.claude/skills/data-profiler/scripts/profile_data.py` and `SKILL.md`). Tested on telco-churn: no `[0-9]{4}-[A-Z]{5}` values in the output; `TotalCharges` shows 11 missing.
**By:** Shay

### 2026-12-02 · Report defaults and the Word reference template
**Decision:** Every report follows these defaults (full rules in `.claude/skills/report-standards/SKILL.md`, "Report defaults"):
- Letter page, 1-inch margins, body text 11 pt minimum. Cut words, never shrink text or margins.
- Finding-first title. Structure: Executive summary (key numbers in the first 3 sentences), Approach, Findings (bold one-line takeaway, then numbers), Limitations (3 bullets at most), What's next.
- Method details, software output, licence status, and trace files go in the README, not the report.
- Tables: numbered caption, group size in its own column, label rows, bold total row, numbers right-aligned and text left-aligned, same decimals throughout, CIs in brackets, short note below.
- P-values below 0.001 show as "p < 0.001".
- Charts: same font as the report, saved at the size shown, numbered "Figure N".
- No-names rule narrowed: no names of people in the data. An author byline is allowed.
- Word reports render with `.claude/skills/report-standards/reference.docx` via `format: docx: reference-doc:`.
- Worked example: `demos/telco-churn/report/report.qmd`.

**Why:** Shay's polish requests on the telco-churn Word report made these the standard, so later reports do not need to be redone by hand.
**Source:** telco-churn demo, issue #6, Shay's polish requests (commit 7de5302); new template `.claude/skills/report-standards/reference.docx`.
**Status:** Approved 2026-12-02. Skill updated 2026-12-02 (`.claude/skills/report-standards/SKILL.md`).
**By:** Shay

### 2026-12-02 · Writing standard: reader settings and professional voice
**Decision:** Reports and charts have an explicit reader setting.
- **technical** (default): a data science graduate-level audience. Precise, professional, concise. Standard technical terms without glosses.
- **client** (only when the issue says so): plain, professional business writing for owners and managers. No bracketed glosses.
In both settings: define a term only if the reader wouldn't know it, in a normal sentence, once; lead with the result and its key numbers, with test statistics after the comparison or in the table note; rank factors by effect size, never by comparing test statistics; no questions, asides or study-note phrasing in deliverables.
**Why:** One clear voice per audience, and rankings that reflect effect size rather than sample-size-driven test statistics.
**Source:** issue #9.
**Status:** Approved 2026-12-02. Applied in `report-standards`, `visualization-standards`, `kaplan-meier-survival`, `issue-scoping`, `writer.md` and `CLAUDE.md`; worked example `demos/telco-churn/report/report.qmd`.
**By:** Shay

### 2026-12-03 · `git` agent moves to Haiku
**Decision:** The `git` agent runs on Haiku (was Sonnet). This updates the 2026-11-02 model-tier entry for `git` only.
**Why:** Shay's request, per the 2026-11-02 plan to revisit tiers after the first few projects.
**Status:** Applied in `.claude/agents/git.md` and the team tables in `CLAUDE.md` and `README.md`.
**By:** Shay

### 2026-12-03 · Cost and review rules
**Decision:** `CLAUDE.md` §10 sets the cost and review rules:
- Issues about half a page; cite files and sections, never line numbers.
- Batch questions to Shay in one message; record the answers in the issue as agreed definitions.
- Full review (re-run scripts, trace every number) for new analysis, data, SQL or script changes; light review (read the diff, check wording and consistency) for documentation and wording changes.
- At most two revision rounds per review, then stop and ask Shay.
- Standards and wording changes go in a separate issue from analysis or report rewrites.
- Main session runs on Sonnet for routine sessions; Opus only when Shay asks.
- `COST_LOG.md` logs usage % before and after each session (from `/usage`).
**Why:** Keep each piece of work within one usage window and match review effort to the kind of change.
**Source:** issue #13.
**Status:** Applied in `CLAUDE.md` §10 (and §2 step 6 points to the review levels), `README.md` (skills table) and `projects/_template/COST_LOG.md`.
**By:** Shay

### 2026-12-03 · Word helper is PowerShell
**Decision:** `shared/word_helper.ps1` is written in PowerShell, an exception to the plain-Python rule for repeatable steps (`CLAUDE.md` §4).
**Why:** It drives Word through Windows COM, which PowerShell handles directly with no extra packages.
**Source:** issue #16.
**By:** Shay
