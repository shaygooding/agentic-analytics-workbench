# How data reaches Power BI

**Status:** Decided (Option D, notebook load) 2026-11-09; addendum 2026-11-09; not yet a GitHub issue; work starts after Step 3.
**Created:** 2026-11-09. **Revised:** 2026-11-09 (Shay's new facts, reviewer's 7 fixes, new Option D). **Updated:** 2026-11-09 (workspace renamed, Lakehouse recreated; Open question 10 resolved). **Decided:** 2026-11-09 (see Decision; body reconciled with it; options analysis kept as the record). **Addendum:** 2026-11-09 (Shay's calls on 5 open points, under Decision; body reconciled with it).
**Type:** Architecture decision (how gold tables get from DuckDB into Power BI). Not an analysis.
**Owner of the decision:** Shay (decided 2026-11-09: Option D, notebook load)
**Depends on:** Step 3 (gold tables). None of `fact_sales`, `fact_cancellations`, or `dim_date` exist yet.

---

## Summary (the answer first)

Lead's recommendation is now **Option D: "B as a one-time proof run", then A
as the real model.** As soon as Step 3 produces the gold tables, export them
to Parquet, load them once into the Fabric Lakehouse that already exists
(`online_retail_lakehouse` in workspace `revenue-intelligence`, SH2), make a semantic model from them, and take dated screenshots. No
ongoing upkeep in Fabric. Then build the maintained model in Power BI Desktop
as a Power BI Project (PBIP) in the repo (Option A), which anyone who clones
the repo can rebuild without a trial. Per decision, the load uses a
**notebook** (a reviewable PySpark file in the repo) as the first choice;
the click-through upload + "Load to tables" is an approved fallback
(Addendum, point 2).

Two new facts changed the answer: the trial works and a Lakehouse exists
(SH2), and "The job posting names Fabric in the core responsibilities." (SH4).
The trial window is now the scarce resource, so the Fabric run goes first,
not last (reviewer's "the order is backwards" point).

**When the README may name Fabric** (corrected 2026-11-09 per the Addendum,
point 3): **only if the D run actually happened before the trial ends
(~2027-01-07), meaning the five gold tables were exported and count-checked
AND loaded into the Lakehouse with matching row counts.** The README then
claims only what ran, with dates, in the wording that matches the run (see
Option D, point 4, and Acceptance criteria). If D never runs before the trial
ends, the README says nothing about Fabric. **2026-12-14 governs only whether
to revisit C**; it is not a deadline for the Fabric line. (Lead's earlier
draft used 2026-12-14 as a cut-off for the Fabric line. That reading was
wrong.) Full reasoning is in "Lead's recommendation" near the end.

---

## Decision

Decided 2026-11-09 by Shay: Option D, notebook load.

Shay's decision, quoted exactly (R3):

> "Issue 002 decision: Option D with a notebook load.
> - Right after Step 3 (gold tables built and count-checked), run one Fabric pass: upload the Parquet files, load them with a PySpark notebook that sets column types explicitly, and let Fabric build a default semantic model. Dated screenshots; scribe logs evidence.
> - The notebook lives in the repo as a reviewable .py file (agents write it, I run it in the browser). Any DAX written for the Fabric side copies the repo's DAX, so there's only one source of truth for measures.
> - Option A (.pbip in the repo) is the main model, built without time pressure, and it's what the README describes in full.
> - The Fabric side is a dated proof run, not maintained in step with A.
> - README claim, once it runs: "Gold tables loaded into a Fabric Lakehouse with a PySpark notebook and modeled in Fabric on <date>; trial capacity, may no longer be live."
> - Revisit C (keeping both in step) only if the D run takes under a day and time remains before 2026-12-14."

### Addendum 2026-11-09 (Shay's calls on open points)

Shay's calls on the open points, quoted exactly (R3):

> "1. "and modeled in Fabric" requires a dated screenshot of the Fabric semantic model with the star-schema relationships set. Without it, the README line ends at "...with a PySpark notebook on <date>."
> 2. Upload fallback approved, with matching wording: "...loaded into a Fabric Lakehouse using Load to tables on <date>."
> 3. No change. The Fabric line appears only if D actually ran, whenever that is before the trial ends. 2026-12-14 only governs revisiting C.
> 4. The resume line may be shorter than the README line, never stronger, and must not imply ongoing or production use.
> 5. Accepted. If repo DAX exists at run time, copy it; otherwise no measures on the Fabric side, and nothing claims Fabric measures."

Shay's order, quoted exactly (R3):

> "Order after (b): (c), then (d), then the analysis/00 redaction fix, before anyone reruns rebuild step 1."

Lead's mapping (not Shay's words): point 1 answers Open question 15; point 2
answers Open question 14; point 3 corrects lead's reading of the gate in Open
question 2; point 4 answers Open question 13; point 5 accepts lead's note
that no repo DAX at run time means no Fabric measures. The letters (b), (c),
(d) in the order refer to the coordinator's commit plan, not to steps in
this issue; this file is part of commit (d), per the coordinator.

How the body follows this decision and its addendum (lead's notes; Shay's
words above are not changed):

- **DAX in Fabric.** Earlier drafts said D keeps "no model logic in Fabric".
  Per decision: any Fabric DAX is copied from the repo's DAX; the repo is the
  single source of truth for measures. Fabric DAX is optional, not required.
  Per Addendum point 5: if no repo DAX exists at run time, the Fabric model
  has no measures, and nothing claims Fabric measures.
- **Default semantic model.** Whether Fabric builds a default semantic model
  on its own is still unverified [U12]; the screenshots show a "New semantic
  model" button (SH2). If no default model exists, Shay creates one with "New
  semantic model" [S7]. The screenshot requirement is unchanged.
- **README claim.** Per the Open question 16 note below (2026-11-09), every
  README Fabric line uses Shay's single template: first bracket = the load
  method that actually ran; "and modeled in Fabric" only with the dated
  relationships screenshot (Addendum point 1); the ending "; trial
  capacity, may no longer be live" always included. This replaces the
  separate wordings in Addendum points 1 and 2. See Option D, point 4.
- **When the Fabric line appears.** Per Addendum point 3, only if D actually
  ran before the trial ends (~2027-01-07). 2026-12-14 governs only the C
  revisit. Lead's earlier reading (Fabric line dropped if a 2026-12-14 gate
  was missed) is withdrawn throughout this file.
- **C revisit.** Shay's condition (the D run takes under a day and time
  remains before 2026-12-14) replaces C's earlier role. Workstreams now
  follow D with the notebook load, then A.
- **Upload fallback.** Approved (Addendum point 2). The notebook is still the
  first choice; "Load to tables" is used only if the notebook does not run.
- **Resume line.** Per Addendum point 4: may be shorter than the README line,
  never stronger, and must not imply ongoing or production use.

Note 2026-11-09 (Open question 16, decided). Shay's call, quoted exactly
(R3):

> "All README variants use one template:
> "Gold tables loaded into a Fabric Lakehouse [with a PySpark notebook | using Load to tables] [and modeled in Fabric] on <date>; trial capacity, may no longer be live."
> - First bracket: whichever load method actually ran.
> - Second bracket: only with a dated screenshot of the semantic model with star-schema relationships set.
> - The ending is always included.
> This replaces the separate wordings in points 1 and 2 without changing my original decision text."

---

## Glossary (plain English)

- **PBIP** (Power BI Project): a way to save Power BI work as a folder of
  text files instead of one binary `.pbix` file, so git can track changes.
- **TMDL** (Tabular Model Definition Language): the text format PBIP uses for
  the semantic model (tables, relationships, measures).
- **PBIR** (Power BI enhanced report format): the text format PBIP uses for
  report pages and visuals.
- **Semantic model**: the tables, relationships, and measures Power BI
  reports are built on.
- **OneLake**: Fabric's single storage area, where Lakehouse files and tables
  live.
- **Delta** (Delta Lake table): a table stored as Parquet files plus a change
  log; the standard table type in a Fabric Lakehouse.
- **V-order**: a Microsoft write setting that arranges Delta's Parquet files
  so Power BI reads them faster.
- **Direct Lake**: a Power BI mode that reads Delta tables in OneLake
  directly, without importing a copy.
- **DirectQuery**: a Power BI mode that sends each query to the source
  instead of storing a copy. Mentioned only because Direct Lake on OneLake
  cannot fall back to it [S8].
- **F SKU / F64**: sizes of paid Fabric capacity (computing power you rent).
  F64 is the size at which viewers can see shared content without their own
  paid license [S6].
- **Soft-deleted**: marked as deleted but still restorable for a short time.
- **Orphan check**: a count of fact-table rows whose key has no match in the
  dimension table (expected 0).

---

## Goal

Decide how the five gold tables (`fact_sales`, `fact_cancellations`,
`dim_date`, `dim_customer`, `dim_product`) get from the local DuckDB database
into Power BI. The choice has to survive the trial end date, let someone who
clones the repo rebuild the work, and follow Shay's rule: "never claim Fabric
in README/resume unless it actually runs in Fabric." The audience is a hiring
manager for revenue intelligence / SaaS analytics roles. This is a
setup and plumbing decision. It makes no analysis claims.

---

## Project folder and deliverables

- Project folder: `projects/revenue-intelligence-fabric/` (all new files live
  here).
- Deliverables for the chosen option:
  - Export script: `etl/NN_export_gold_parquet.py` (NN = next number after the
    Step 3 gold scripts; name is a proposal).
  - Parquet exports: `data/processed/gold/*.parquet`. **Not committed.**
    `.gitignore` line 33 (`**/data/processed/*`) ignores them (line 8,
    `projects/*/data/processed/*`, also matches). **Why (Shay, quoted
    exactly):** "the dataset is public; data stays out of git for size,
    binary files (.abf), and reproducibility (rebuild from the download +
    scripts). Note the free-text staff-name finding as the one privacy
    reason." [SH5] The one privacy reason is issue 001's finding that free-text
    product descriptions can hold staff first names. The existing rule is
    `team/decisions.md`, 2026-11-02 entry ("Raw and processed data stay
    local") [R2]. That rule's client-privacy reason does not apply to this
    public dataset (UCI Online Retail II; README line 10 says CC BY 4.0).
  - Power BI Project: saved by Shay into `powerbi/` (folder exists, holds only
    `.gitkeep`). Proposed short name: `revenue.pbip`, because of the Windows
    260-character path limit (see Risks) [N2]. A save creates
    `.pbi/localSettings.json` (user and machine settings) and
    `.pbi/cache.abf` (a local copy of the model **and its data**) [N2]; both
    must be git-ignored before the first save (see Workstreams). The rest of
    the folder layout is not verified here [U4].
  - D and B, notebook route only: a load notebook as a repo text file.
    Proposed path: `fabric/01_load_gold_to_delta.py` (name and folder are a
    proposal).
  - README update: `README.md` (rebuild steps; dated Fabric line if D or B
    runs). The fix to existing Fabric wording is a **separate commit**, not
    part of this issue (Open question 3).
  - Screenshots, if any go in the README: `docs/screenshots/` (exists, holds
    only `.gitkeep`).
  - Lakehouse and any Fabric semantic model live in Fabric, not in the repo.
- Cost log: `COST_LOG.md` (exists).
- Reproduction: README lists the steps in order, from the UCI download to
  opening the PBIP, and suggests cloning to a short path (see Risks).
- Read-only inputs: `data/raw/online_retail_II.xlsx`,
  `data/raw/online_retail_ii_combined.csv` (made by
  `analysis/00_profile_raw.py`), and the gold tables in
  `data/duckdb/revenue.duckdb` (ignored by `.gitignore` line 48).

---

## Context

- **Data notes:** no `DATA_NOTES.md`. Data notes live in `docs/` (see issue
  001, Context). Gold-table notes will come from Step 3.
- **Skills that apply:** `data-profiler` (data-intake, export row-count
  notes), `visualization-standards` and `chart-vision-qa` (viz, only if a
  screenshot goes into the README), `report-standards` (writer, for the README
  section), `retro` (scribe). There is **no Power BI, DAX, TMDL, or Fabric
  skill** in `.claude/skills/` (see Assumptions to confirm).
- **Related issues:** 001 (`docs/issues/001-unknown-product-codes.md`), closed.
  Its follow-up rule matters here: the cancellations fact uses the same
  `is_product_code = TRUE` filter, so every row joins to `dim_product`.
- **Reproduction chain today (from repo files):** download the UCI file to
  `data/raw/` (README lines 10-12), then `analysis/00_profile_raw.py` (makes
  the combined CSV), then `etl/01_load_bronze.py` to
  `etl/05_build_dim_product.py`, then the Step 3 gold scripts (not built).
  There is no `requirements.txt` or other dependency file in the repo, so
  library versions are not pinned. The coordinator reports DuckDB 2.0.0 from
  earlier runs; lead did not check this (claim U8).
- **Fabric wording already in the repo:** README lines 1 and 3,
  `sql/01_clean_transactions.sql` line 5, `analysis/00_profile_raw.py`
  line 15 [R4][R5]. Fixing these is now a separate commit (step 4, writer),
  outside this issue (Open question 3). This issue only adds the dated Fabric
  line for what actually runs.
- **Trial status (updated):** commit 7dd1424's subject says "Fabric trial
  blocked; support ticket filed" [R3]. Shay, 2026-11-09: "Trial is active
  since 2026-11-09 (the 11-08 "blocked" note predates the hotspot
  workaround)." Dated screenshot evidence (SH2,
  `docs/evidence/2026-11-09-fabric-lakehouse-check.md`, section "Update
  2026-11-09 (after rename)") shows app.fabric.microsoft.com, Lakehouse
  "online_retail_lakehouse" in workspace "revenue-intelligence", "Trials
  activated: 59 days left", and empty Tables and Files. "New semantic model"
  was greyed out in the first screenshot (2:19 PM) and appears enabled in
  the second (2:33 PM), even though both show empty Tables. So lead does not
  rely on the button being disabled until tables exist.
- **Naming mismatch: resolved 2026-11-09.** The first Lakehouse and
  workspace were named "shopify", but the data is UCI Online Retail II.
  Shay renamed the workspace to "revenue-intelligence" and recreated the
  Lakehouse as "online_retail_lakehouse" (SH2, evidence update). Shay
  confirmed the first Lakehouse ("shopify_revenue_lakehouse") was deleted;
  a third screenshot shows the workspace with only online_retail_lakehouse
  and its SQL analytics endpoint (SH6). See Open question 10.
- **The role (updated):** "The job posting names Fabric in the core
  responsibilities." (SH4).
- **`.gitignore` status (updated):** the rules `**/.pbi/cache.abf` and
  `**/.pbi/localSettings.json` are **committed** in 546e46e (2026-11-09,
  "Ignore Power BI local cache and settings files"; `.gitignore` line 50
  comment, lines 51-52 rules). The reviewer re-ran `git check-ignore`: both
  files are ignored, a sample `.tmdl` is not ignored, and
  `data/processed/gold/*.parquet` is ignored by line 33.

---

## Agreed definitions (Shay's context, quoted exactly)

- Gold tables: "Gold tables (built in Step 3, not yet): fact_sales,
  fact_cancellations, dim_date, plus existing dim_customer and dim_product,
  all in DuckDB."
- Trial deadline: "Fabric + Power BI trials expire ~2027-01-07 (59 days from
  2026-11-09)."
- Trial status: "Trial is active since 2026-11-09 (the 11-08 "blocked" note
  predates the hotspot workaround)."
- Job posting: "The job posting names Fabric in the core responsibilities."
- Fabric rule: "Rule: never claim Fabric in README/resume unless it actually
  runs in Fabric."
- Audience: "Target audience: [revenue intelligence / SaaS analytics roles; specific role redacted 2026-11-09 at Shay's request]."
  Note 2026-11-09: the original quote named a specific employer and role;
  per Shay, public files describe the target generically. The meaning is
  unchanged.
- Division of work: "Split: agents write repo text files; I do all
  browser/Power BI Desktop work."
- The options, as Shay wrote them:
  - "A) Export gold tables from DuckDB to Parquet -> Power BI Desktop (local
    .pbip)"
  - "B) Load into a Fabric Lakehouse (upload or notebook) -> Power BI on
    Fabric"
  - "C) A now, B once the semantic model is stable"
  - D: "B as a one-time proof run" (Shay's words). Shay's description, as
    relayed: after Step 3, upload gold tables, Load to tables, default model,
    dated screenshots, no ongoing maintenance; then A as the real model.
  - Load method to weigh within B and D: "a notebook-based load".

---

## Options

Claim IDs in brackets (e.g. [S1]) point to the sources table at the end.
Anything marked [U#] is unverified. [J#] marks lead's judgment. Menu and
button names are approximate unless a source names them [U9].

### Option A: DuckDB to Parquet to Power BI Desktop (local .pbip)

**1. Effort**

Agent steps (repo text files only):
1. data-intake writes `etl/NN_export_gold_parquet.py`. It runs
   `COPY <table> TO '<file>.parquet' (FORMAT parquet)` for each of the five
   tables [S10] into `data/processed/gold/`. DuckDB's `COPY` overwrites an
   existing file without warning [S10], so the script prints each file's row
   count and compares it to the DuckDB table count (expected difference 0).
   (`EXPORT DATABASE` can write every table as Parquet in one step [S10], but
   it would also export bronze and silver, so per-table `COPY` is proposed.)
2. data-intake runs the script and pastes the counts into this issue.
3. The `.pbi` ignore rules are already committed (546e46e), so they are in
   place before Shay's first PBIP save. git checks them with
   `git check-ignore` after the save [N2].
4. writer adds the rebuild steps to the README.

Shay's steps (Power BI Desktop; menu names approximate [U9]):
1. Open Power BI Desktop. Get data, then Parquet. Enter the path to
   `data/processed/gold/fact_sales.parquet` [S4]. Load. Repeat for the other
   four files.
2. In Transform data (Power Query), check each column's type. Optionally make
   one text parameter for the gold folder and point all five sources at it,
   so a cloner changes one path, not five [U5].
3. In Model view, draw the relationships from each fact table to
   `dim_date`, `dim_customer`, and `dim_product`, on the key columns
   data-intake lists in its hand-off (gold column names are not final yet).
   Mark `dim_date` as the date table.
4. Build one check page: a table of row counts per table, to compare with
   the export counts.
5. Save as a Power BI Project into `powerbi/` as `revenue.pbip` [S5]. This
   stores the semantic model as TMDL files and the report as PBIR [S5], and
   creates `.pbi/localSettings.json` and `.pbi/cache.abf` [N2].
6. **Check, not discovery:** run `git status` and `git check-ignore` on both
   `.pbi` files and paste the output. Desktop can open a project without
   `cache.abf` [N2], so ignoring it does not break a cloner's copy.

Effort level [J2]: lowest of the four. One small script; about six Desktop
tasks for Shay; no browser work.

**2. Trial risk**

- Nothing in Option A uses Fabric, so the Fabric trial ending removes nothing.
- The Parquet files and the PBIP folder are local files. They do not depend on
  any trial.
- Power BI Desktop is a free download [N1]. It needs 64-bit Windows 10 or
  later, .NET 4.7.2 or later, WebView2, and a CPU with AVX; only the latest
  monthly version is supported; Windows Server is not supported [N1].
- Risk only appears if Shay publishes to the Power BI service. A free license
  can publish only to My workspace; other workspaces need Pro or Premium Per
  User (PPU), and sharing needs a paid license unless the content sits on
  Premium or Fabric F64+ capacity [S6]. What happens to published content when
  the Power BI (Pro) trial ends is not confirmed [U2]. Option A does not need
  publishing at all.

**3. Reproducibility**

Yes, without any trial, if the cloner can run Power BI Desktop (needs 64-bit
Windows 10 or later, among other requirements [N1]). The cloner:
1. Downloads the UCI file into `data/raw/` (raw data is not committed).
2. Runs `analysis/00_profile_raw.py`, `etl/01` to `etl/05`, the Step 3 gold
   scripts, and the export script.
3. Opens the `.pbip`, points the folder path at their own
   `data/processed/gold/`, and refreshes. Because `cache.abf` is not in git,
   Desktop opens the project without it [N2] and the refresh loads the data.

Gaps: no dependency file pins library versions (see Context); the Parquet
path in Power Query is a full local path unless the parameter in step A2
works as hoped [U5]; a deep clone location can hit the 260-character path
limit [N2] (see Risks).

**4. What the README can honestly claim**

"ETL and modeling in Python and SQL on DuckDB; gold tables exported to
Parquet; star-schema semantic model and report in Power BI Desktop, saved as a
Power BI Project (TMDL) in source control." **No mention of Fabric.**

**5. What it shows a hiring manager [J1]**

- A full pipeline a reviewer can clone and rerun, with reconciliation docs
  already in `docs/`.
- Model logic as readable text in git: measures and relationships show up in
  TMDL files [S5], so a reviewer can read them in a pull request without
  opening Power BI.
- Weakness (larger now): the posting names Fabric in the core
  responsibilities (SH4), and A alone shows no Fabric use at all.

**6. Rework if we switch later (A to B)**

- Unchanged: all `analysis/`, `etl/`, `sql/` files, and the export script.
  The Parquet files can be the upload input for B, because "Load to tables"
  accepts Parquet [S7], and a notebook can read Parquet from the Lakehouse
  Files area [S11].
- New: the Lakehouse content (in Fabric, not the repo); optionally a notebook
  file.
- Semantic model: either (a) a new Fabric model built from the Lakehouse
  [S7], with relationships and measures entered again (two copies to keep in
  sync), or (b) the PBIP model's data sources changed from Parquet to the
  Lakehouse. Which TMDL files change in (b) is unverified [U4]. Whether the
  PBIR report keeps working when the source changes but table and column
  names stay the same is unverified [U6].
- `README.md` and `docs/` text that describe what runs where.

### Option B: Fabric Lakehouse to Power BI on Fabric

**1. Effort**

Agent steps (repo text files only):
1. data-intake writes the same export script as A (Parquet is the input) and
   runs it.
2. Notebook route only: data-intake writes the load notebook as a repo text
   file (see "Load method" below).
3. writer adds dated, honest wording to the README (see point 4).
4. git: only if Shay chooses Fabric Git integration, and only with her
   go-ahead (it writes to GitHub [S9]).

Shay's steps (browser; menu names approximate unless from [S7] or SH2):
1. ~~Confirm the trial works~~: done (SH2). Use the existing Lakehouse
   `online_retail_lakehouse` in workspace `revenue-intelligence` (SH2,
   evidence update; Open question 10 resolved).
2. In Lakehouse explorer, under Files, upload the five Parquet files [S7]
   (the docs describe this route for small files [S7]; file sizes are not
   known until Step 3).
3. Load the files into tables, by one of the two methods under "Load method"
   below.
4. Check row counts against the export counts (a notebook cell prints them
   on the notebook route; on the upload route the tool is not yet chosen
   [U9]).
5. From the Lakehouse ribbon, choose "New semantic model" (SH2; named "New
   Power BI semantic model" in [S7]) and pick the five tables.
6. In the model, add relationships, mark the date table, and add measures.
   Whether the browser model editor covers all of this is unverified [U7].
7. Create a report with a row-count check page; take dated screenshots.
8. Optional: connect the workspace to GitHub with Fabric Git integration
   [S9]. This stores item definitions (Lakehouse metadata, notebooks,
   semantic models, with some exceptions and some parts in preview), but
   **not** table data or Files [S9].
9. Keep the model and report working in Fabric until the trial ends, and
   decide what happens after.

Effort level [J2]: highest. Same export work as A, plus about nine browser
tasks, plus ongoing upkeep, plus a hard deadline.

**2. Trial risk**

- The Fabric trial lasts 60 days unless cancelled [S1]. SH2 shows "59 days
  left" on 2026-11-09, which matches ~2027-01-07.
- When it ends, non-Power BI Fabric items (notebooks, pipelines, lakehouse)
  stop working until the workspace is on a paid F or P capacity [S1].
- Content is kept in OneLake for 7 days and can be reactivated by assigning a
  paid capacity [S1]. If a capacity is cancelled or deleted, these items are
  soft-deleted and can be restored if reassigned to a same-region capacity
  within 7 days [S2].
- After that window, items may be permanently unrecoverable. This comes from
  community answers, not official docs [S3, community]. A reported trial-end
  banner says "you won't be able to work with Fabric items you created during
  the trial unless you buy Microsoft Fabric or move them to a Power BI
  Premium capacity" [S3, community].
- A Direct Lake semantic model reads Delta tables in OneLake and is licensed
  only through Fabric capacity (F SKUs) [S8]. So a Direct Lake model would
  likely stop working after the trial too. That is lead's reading of [S8],
  not a statement in it. Whether the Lakehouse's "New semantic model" is
  Direct Lake by default is unverified [U10].
- What happens to Power BI items (reports, models) at the Power BI (Pro)
  trial end is unverified [U2].
- In short: after about 2027-01-07 plus 7 days, the Lakehouse and its tables
  **may be gone** unless Shay pays [S1][S2][S3, community]. Repo files and
  screenshots survive. Git integration would keep item definitions, not data
  [S9].

**3. Reproducibility**

Not without a trial or paid Fabric capacity. A cloner could read the export
script and any notebook, but to rebuild they would need their own Fabric
capacity, a re-upload of the data (table data is not in git [S9]), and the
model rebuilt or re-bound (Direct Lake connection strings are not
auto-bound [S9]). The ETL itself still runs locally in DuckDB.

**4. What the README can honestly claim**

Only what actually ran, with dates. Something like: "Gold tables were loaded
into a Microsoft Fabric Lakehouse as Delta tables and served to Power BI
through a Fabric semantic model, on a Fabric trial capacity (November 2026 to
January 2027). The ETL ran locally in DuckDB." It **cannot** say "ETL into a
Fabric Lakehouse", because the cleaning and modeling ran in DuckDB. It should
say the Fabric items may no longer be live and point to screenshots.

**5. What it shows a hiring manager [J1]**

- Hands-on use of Fabric terms the posting's core responsibilities may cover
  (SH4): Lakehouse, Delta, semantic model, possibly Direct Lake.
- Weaknesses: the main deliverable may die after the trial; a reviewer cannot
  rerun it; the "ETL" part is still local.

**6. Rework if we switch later (B to A, e.g. after the trial ends)**

- Largest rework of the four. A local model would have to be built from
  scratch in Desktop, because a Direct Lake model cannot run without Fabric
  capacity [S8], and Direct Lake on OneLake has no DirectQuery fallback [S8].
- Model definitions are only in the repo if Git integration was used [S9];
  otherwise relationships and measures must be re-entered by hand.
- Files that change: new PBIP folder in `powerbi/`, README, `docs/`.

### Option C: A now, B once the semantic model is stable

*Per decision (2026-11-09): C is not chosen. It is revisited only if "the D
run takes under a day and time remains before 2026-12-14" (Shay, Decision).
The analysis below is kept as the record.*

**1. Effort**

All of A first, then the B steps (Lakehouse load, Fabric model,
screenshots). The export script and Parquet files are reused [S7]. Extra
cost: the model's relationships and measures exist twice (PBIP and Fabric)
unless B repoints the PBIP model (see A, point 6).

**2. Trial risk**

- The A part has no trial risk (see A).
- The B part has all of B's risk, with the least time of any Fabric option:
  B starts only after Step 3 **and** after the A model is stable.
- **Gate test** (lead's original proposal for C, kept as the record; it does
  not apply to D, see Addendum point 3): by 2026-12-14, the five gold tables
  are exported and count-checked AND loaded into the Lakehouse with matching
  row counts. If not met, drop B. (2026-12-14 is 24 days before ~2027-01-07;
  lead's choice [J3].)
- When the trial ends, the repo still has a working A build.

**3. Reproducibility**

Same as A for the main path. The B part is documented but not rebuildable
without Fabric capacity (same as B).

**4. What the README can honestly claim**

- Before B runs, or if the gate is missed: same as A (no Fabric).
- After B runs: A's wording, plus one dated, separate line in the style of B,
  point 4, saying the Fabric items may no longer be live.

**5. What it shows a hiring manager [J1]**

A rebuildable, git-readable project (A), plus Fabric use with honest dates,
if B happens. Main risk: B is squeezed to the end of the trial and either
misses the gate or lands half-done.

**6. Rework if we switch later**

- Dropping B at the gate: no rework.
- Adding B: as in A, point 6 (two model copies, or a repoint [U4][U6]).

### Option D: "B as a one-time proof run", then A as the real model

*Chosen 2026-11-09, notebook load (see Decision). Where this section and the
Decision differ, the Decision wins; the differences are marked "Per
decision".*

**1. Effort**

Order: Step 3, then the Fabric run right away, then A.

Agent steps (repo text files only):
1. data-intake writes and runs the export script (same as A, step 1).
2. Notebook route: data-intake writes the load notebook (see "Load method").
3. writer adds the dated Fabric line to the README after the run (point 4).
4. Then all of A's agent steps.

Shay's steps:
1. Fabric run (browser), once: upload the five Parquet files to Files [S7];
   load them into tables by running the notebook [S11] (first choice, per
   decision), or with "Load to tables" [S7] if the notebook does not run
   (approved fallback, Addendum point 2); check row counts; choose "New
   semantic model" (SH2) and pick the five tables. **If the model is to be
   claimed** ("modeled in Fabric"), set the star-schema relationships (each
   fact table to `dim_date`, `dim_customer`, and `dim_product`) and take a
   dated screenshot of the semantic model showing them (Addendum point 1).
   Whether the browser model editor can set relationships is still
   unverified [U7]; if it cannot, the model is not claimed and the README
   line is shortened (point 4). Add a row-count check page only if the
   editor allows [U7]. Take dated screenshots. No upkeep afterwards. Shay
   called this a "default model"; whether Fabric also creates a default
   model automatically is unverified [U12]. If no default model exists,
   Shay creates one with "New semantic model" [S7]; the screenshot
   requirement is unchanged.
   Per decision and Addendum point 5: if repo DAX exists at run time, it is
   copied into the Fabric model; otherwise the Fabric model has no measures,
   and nothing claims Fabric measures. The repo is the single source of
   truth for measures.
2. Then A's six Desktop steps, as the maintained model.

Effort level [J2]: A's effort plus about five browser tasks. Less than C,
because no measures or relationships are kept in sync in Fabric.

If D does not run before the trial ends: no Fabric line in the README. If
the notebook itself did not run in Fabric (it failed, the upload fallback
was used, or D never ran), the notebook file (if written) stays with a "Not
run in Fabric" header, or is removed if Shay prefers (Open question 12).

**2. Trial risk**

- The Fabric run happens as early as possible in the trial window, so it has
  the most slack of any Fabric option.
- When the Fabric line appears: same as Summary (Addendum point 3). It
  needs only that D actually ran before the trial ends (~2027-01-07). If D
  never runs, no Fabric line; A still ships. 2026-12-14 governs only the C
  revisit.
- After the trial, the Fabric items may be gone [S1][S2][S3, community]. That
  is acceptable by design: nothing the README links to depends on them, and
  the evidence is dated screenshots plus, on the notebook route, the
  notebook file in the repo.

**3. Reproducibility**

- Main path (A): fully rebuildable without a trial.
- Fabric run: not rebuildable without Fabric capacity [S1][S9]. On the
  notebook route, a reader can read the load logic. A rerun would also need
  their own capacity, a Parquet upload to Files, and a Lakehouse attached to
  the notebook, and importing the file is unverified [U13] [J1]. On the
  upload route, only the README's description and screenshots remain.

**4. What the README can honestly claim**

**Per decision, Shay's original README wording, quoted exactly (the
notebook-plus-screenshot case of the template below):**
"Gold tables loaded into a Fabric Lakehouse with a PySpark notebook and
modeled in Fabric on <date>; trial capacity, may no longer be live."
The README describes A in full (Decision). Per the Open question 16 note
(Addendum, 2026-11-09), every variant of the Fabric line uses Shay's single
template, quoted exactly: "Gold tables loaded into a Fabric Lakehouse [with
a PySpark notebook | using Load to tables] [and modeled in Fabric] on
<date>; trial capacity, may no longer be live." Rules:
- First bracket: the load method that actually ran (notebook, or the
  approved "Load to tables" fallback).
- Second bracket ("and modeled in Fabric"): only with a dated screenshot of
  the Fabric semantic model with the star-schema relationships set (Addendum
  point 1). This applies to either load method.
- The ending "; trial capacity, may no longer be live" is always included.
This replaces the separate wordings in Addendum points 1 and 2.

Lead's earlier draft wording, kept as the record: "On <date> (Fabric trial
capacity), the five gold tables were loaded once into a Microsoft Fabric
Lakehouse as Delta tables using a PySpark notebook
(`fabric/01_load_gold_to_delta.py`), and a Power BI semantic model was
created from them. This was a one-time proof run; the Fabric items may no
longer be live. Screenshots: `docs/screenshots/`. The ETL runs locally in
DuckDB; the maintained model is the Power BI Project in `powerbi/`."
Resume line (Addendum point 4): it may be shorter than the README line,
never stronger, and must not imply ongoing or production use.

It **cannot** claim: ETL in Fabric; a Fabric pipeline; ongoing, live, or
production Fabric reporting; Direct Lake (unless confirmed [U10]); "modeled
in Fabric" without the dated relationships screenshot (Addendum point 1);
measures written in Fabric (per decision, any Fabric DAX is a copy of the
repo's DAX; with no repo DAX at run time there are no Fabric measures,
Addendum point 5).

**5. What it shows a hiring manager [J1]**

- Real, dated Fabric use, which the posting now asks for (SH4), within the
  Fabric rule (only what ran, dated).
- A rebuildable, git-readable main model (A).
- On the notebook route: a readable PySpark/Delta file showing how the load
  was meant to work. Proof that it ran is still the dated screenshots and
  run date.
- Weakness: the Fabric part is small (load plus model; measures only if
  copied from the repo's DAX). The README must not dress it up.

**6. Rework if we switch later**

- D to A only: none; the Fabric line stays as a dated, historical fact.
- D to C (more Fabric later): build on the same Lakehouse tables if the trial
  is still live; model duplication as in C.

### Load method within B and D: upload + "Load to tables" vs notebook

| | Upload + "Load to tables" | Notebook-based load |
|---|---|---|
| How it works | Upload Parquet to Files, then "Load to tables" per file; writes Delta (V-order); no custom schema [S7] | Upload Parquet to Files; notebook reads `spark.read.parquet("Files/…")` and writes a managed Delta table with `df.write.mode("overwrite").format("delta").saveAsTable("name")` [S11] |
| Effort: agents | None beyond the export script | data-intake writes one notebook file with explicit casts and a row-count cell [S11][S12] |
| Effort: Shay | Five clicks-through, then a count check (tool not chosen [U9]) | Upload files, get the notebook into Fabric (import of an agent-written file without Git integration is unverified [U13]; fallback: paste cells), attach the Lakehouse, run |
| Schema control | None; types are inferred [S7] | Explicit casts; `.option("overwriteSchema","true")` if the schema changes; cast columns on merge-field errors [S12] |
| Reproducibility | Steps live only in README text and screenshots | Load logic lives in the repo; a reader can follow the load logic; a rerun also needs their own capacity, a Parquet upload and a Lakehouse attached to the notebook; importing the file is unverified [U13]. Caveat: the repo file must match what ran (drift risk) |
| README claim | "loaded using 'Load to tables'" | "loaded using a PySpark notebook (path)" |
| Hiring manager [J1] | Shows clicking through Fabric | Shows PySpark, Delta, and schema handling a reviewer can read |
| Rework later | None | Notebook can be reused if more Fabric work follows; with Git integration Fabric would store it as `notebook-content.py` in a `Name.Notebook/` folder, outputs not synced [S13], so the file format may change |
| Main risk | Type surprises found late (DuckDB Parquet types vs Delta [U14]) | Spark errors on first run; time spent debugging in the browser |

Lakehouses support only managed tables [S12]; both methods produce managed
tables. Lead's preference: notebook, with upload as a timeboxed fallback
(one working session) [J4]. *Decided 2026-11-09: notebook load (see
Decision); upload + "Load to tables" approved as the fallback (Addendum
point 2). The one-session timebox is lead's proposal [J4], not part of
Shay's wording.*

### Side-by-side

| | A: Parquet to Desktop | B: Fabric Lakehouse | C: A now, B later | D: one-time Fabric proof, then A |
|---|---|---|---|---|
| Needs a trial | No [N1] | Yes [S1] | Only for the B part | Only for the proof run |
| When Fabric runs | Never | Whole project | After A is stable (late) | Right after Step 3 (early) |
| Shay's manual work [J2] | About 6 Desktop tasks | About 9 browser tasks + upkeep | A's tasks, then B's | About 5 browser tasks, then A's |
| Survives trial end | Yes (local files) | Data may be gone after 7 days [S1][S2][S3, community] | A part yes | A yes; Fabric part may be gone, by design |
| Cloner can rebuild without a trial | Yes, on 64-bit Windows 10+ [N1] | No [S1][S8][S9] | A part yes | A part yes |
| README may say "Fabric" | No | Yes, only for what ran, dated | Only after B runs | Yes, one dated line for what ran, if D ran before the trial ends (wording per Addendum) |
| Rework if we switch | Moderate [U4][U6] | Large | None if B dropped | None to A; D to C brings back model duplication |

---

## Risks and unknowns

- **Trial window.** Fixed end ~2027-01-07 (SH1, SH2). Every week Step 3 slips
  shrinks the Fabric window. Mitigation: D puts the Fabric run first. The
  Fabric line needs only that D ran before the trial ends (Addendum point
  3); 2026-12-14 matters only for the C revisit.
- **Windows 260-character path limit** can break PBIP saves [N2]. The prefix
  `C:\repos\AgentTeam\analysis-workbench\projects\revenue-intelligence-fabric\powerbi\`
  is already 83 characters, before any PBIP folder or file name. Mitigation:
  short name `revenue.pbip`; README note asking cloners to clone to a short
  path (e.g. `C:\src\`). The full depth of PBIR paths is unverified [U4].
- **TMDL encoding and line endings** (only if agents edit TMDL, Open
  question 7). Edited files must be UTF-8 without BOM, and Desktop uses CRLF
  line endings [N2]. The repo has no `.gitattributes` (lead checked), and the
  coordinator reports `core.autocrlf=true` in system git config (not checked
  by lead [U16]). Mitigation if agents edit TMDL: a `.gitattributes` rule or
  an encoding check, proposed by git, with Shay's go-ahead.
- **Cache file with data.** `.pbi/cache.abf` holds a copy of the data [N2].
  If committed, a large binary file with a full data copy would reach GitHub,
  against Shay's reasons (size, binary files, rebuild from download + scripts;
  see Deliverables) and the existing rule [R2]. Mitigation:
  ignore rules committed before the first save, then `git check-ignore`.
- **DuckDB Parquet types in Fabric.** Whether DuckDB's Parquet types (e.g.
  timestamps, decimals) load cleanly via "Load to tables" or Spark is
  unverified [U14]. The notebook route can cast explicitly [S12].
- **Notebook import.** Whether an agent-written `.py` can be imported into
  Fabric without Git integration is unverified [U13]. Fallback: Shay pastes
  the cells.
- **Notebook drift.** On the notebook route, the repo file must be exactly
  what ran. Mitigation: Shay runs the committed text unchanged and records
  the date; changes go back through data-intake.
- **"shopify" names in screenshots:** resolved 2026-11-09 (Open question
  10). Current names are `online_retail_lakehouse` in `revenue-intelligence`
  (SH2, evidence update); the old Lakehouse was deleted, per Shay (SH6).
  Remaining risk: the first screenshot (2:19 PM) still shows the old names,
  so it must not be published.
- **Power BI items at trial end** [U2]; **default Direct Lake** [U10].

---

## Workstreams and handoffs (per decision: Option D with the notebook load, then A)

Start after Step 3 hands over the five gold tables and their row counts.
Order: export (3), notebook (4), Fabric proof run (5), dated Fabric line (6),
then A (7-8), then QA, README, review (9-14).

0. **reviewer: devil's-advocate pass.** Done on the first draft; this
   revision applies its 7 fixes. Re-check of the revision, including
   Option D: done 2026-11-09 ("Fix first"); its fixes are applied here.
1. **lead: coordination.** Shay's choice is recorded in the Decision section
   (done 2026-11-09; addendum 2026-11-09). Tracks each handoff, the trial
   end (~2027-01-07, the only deadline for the Fabric line) and 2026-12-14
   (the C-revisit date only, Addendum point 3), records how long
   the D run took (for the C-revisit condition), keeps all files in the
   project folder, and asks Shay before any commit. Does not write scripts or
   docs.
2. **git: `.pbi` ignore rules. Done** (546e46e, 2026-11-09). The rules
   `**/.pbi/cache.abf` and `**/.pbi/localSettings.json` are committed, so
   they are in place before Shay's first PBIP save (step 7). Nothing left to
   do here; the check after the save is step 8.
3. **data-intake: export script.** Writes and runs
   `etl/NN_export_gold_parquet.py` (per-table `COPY ... (FORMAT parquet)`
   [S10]) into `data/processed/gold/`. Prints DuckDB count and Parquet count
   per table, plus orphan checks (expected 0). Lists the key columns and
   column types for each table. Follows `data-profiler` for notes in
   `docs/`. Hands counts, keys, and types to Shay, reviewer, and step 4.
4. **data-intake: load notebook.** Writes
   `fabric/01_load_gold_to_delta.py`: reads each file from `Files/` [S11],
   casts columns explicitly [S12], writes managed Delta tables with
   `saveAsTable` [S11], prints row counts. Hands it to Shay. If the notebook
   does not run in Fabric (it fails, the upload fallback is used, or D never
   runs before the trial ends), the file stays in the repo with a header
   comment "Not run in Fabric; <reason> on <date>" so it cannot read as a
   claim, unless Shay prefers to remove it (Open question 12).
5. **Shay: Fabric proof run (right after step 3).** Upload the Parquet
   files, run the notebook (first choice), check counts, use the default
   semantic model (or create one with "New semantic model" [S7] if none
   exists [U12]). If the model is to be claimed, set the star-schema
   relationships and take a dated screenshot of the semantic model showing
   them (Addendum point 1); whether the browser editor allows this is still
   unverified [U7]. Measures: copy repo DAX if it exists at run time;
   otherwise none (Addendum point 5). If the notebook does not run, the
   upload + "Load to tables" fallback is approved (Addendum point 2); lead
   proposes trying the notebook for one working session first [J4]. For any
   Fabric line, the run must happen before the trial ends (~2027-01-07);
   finishing before 2026-12-14 matters only for the C revisit (Addendum
   point 3). Hands counts, screenshots, run date, time taken, which load
   route was used, and whether the relationships screenshot exists to
   writer, reviewer, scribe, and lead.
5a. **scribe: log evidence.** Per decision ("scribe logs evidence"), records
   the run date, counts, and screenshot observations in a dated file in
   `docs/evidence/`, in the style of
   `docs/evidence/2026-11-09-fabric-lakehouse-check.md`.
6. **writer: dated Fabric line.** Adds the README's Fabric line using
   Shay's single template (Open question 16 note in the Addendum; D, point
   4), with the run date filled in, only after step 5 succeeds. First
   bracket = the load method that ran; "and modeled in Fabric" only if the
   dated relationships screenshot exists; the ending "; trial capacity, may
   no longer be live" always included. (The fix to existing
   Fabric wording is the separate step 4 commit, not this step.)
7. **Shay: Power BI Desktop build (A).** Steps A1 to A6, saving as
   `powerbi/revenue.pbip`. Per decision this is the main model, "built
   without time pressure". Step 2 is already done, so this can start any
   time after step 3; the Fabric run (step 5) has priority. Hands
   `git check-ignore` output and check-page counts to git and reviewer.
8. **git: check after save.** Confirms with `git check-ignore` that both
   `.pbi` files are ignored, `git status` shows no `.parquet` or `.abf`
   file, and TMDL files are not ignored.
9. **viz: screenshot QA (only if a screenshot goes into the README).** Runs
   `chart-vision-qa` on each screenshot in `docs/screenshots/` and records
   the result. Follows `visualization-standards`. Hands QA'd images to
   writer. Note: Shay, not viz, builds the Power BI visuals (Open question 5).
10. **writer: README rebuild steps.** Follows `report-standards`. Describes
    A in full (Decision). Adds the
    rebuild steps in order, the short-clone-path note, and the staff-names
    limitation from issue 001. Hands the README to rai and reviewer.
11. **rai: responsible-use check.** Checks README wording for overclaiming
    (Fabric, live links), customer IDs or product descriptions on any
    screenshot (descriptions can hold staff first names, issue 001
    follow-ups), that no published screenshot shows the old "shopify" names
    (Open question 10, resolved), and that no data file
    is committed. Hands findings to reviewer.
12. **reviewer: acceptance check.** Marks every criterion below pass or fail,
    and checks every README claim about Fabric or Power BI against the
    sources table. Failed items go back to the owner.
13. **git: commit and PR on Shay's go-ahead.**
14. **scribe: log.** Records the decision in `team/decisions.md` after Shay
    approves; runs `retro` when the issue closes.

If D does not run before the trial ends: skip step 6 (no Fabric line); the
notebook follows step 4's "Not run" rule; A still ships. C revisit: only if
the D run takes under a day and time remains before 2026-12-14 (Decision);
per Addendum point 3, this is the only thing 2026-12-14 governs. Lead then
brings C to Shay as a new choice, not an automatic next step. The Fabric
side is not maintained in step with A (Decision). Not included:
statistician, modeler (no analysis or model). DAX KPI measures are out of
scope for this issue; any Fabric DAX is a copy of the repo's DAX, and with
no repo DAX at run time there are no Fabric measures (Addendum point 5).

---

## Acceptance criteria

- [x] Shay's choice (A, B, C, or D; and upload or notebook if B or D) is
      written in a Decision section in this file. (Done 2026-11-09: Option
      D, notebook load.)
- [ ] All new files are inside `projects/revenue-intelligence-fabric/`; files
      in `data/raw/` are unchanged.
- [ ] `etl/NN_export_gold_parquet.py` runs from the project folder and writes
      exactly five Parquet files to `data/processed/gold/`.
- [ ] For each of the five tables, the DuckDB row count equals the Parquet row
      count (difference 0). Output is pasted here.
- [ ] Orphan checks print 0 for every fact-to-dimension key.
- [ ] `git check-ignore` confirms every file in `data/processed/gold/` is
      ignored; no `.parquet` file is tracked by git.
- [ ] The `.pbi` ignore rules are committed before the first PBIP save (done:
      546e46e, 2026-11-09), and after the save `git check-ignore` confirms both `.pbi/cache.abf` and
      `.pbi/localSettings.json` are ignored (output pasted). TMDL files are
      not ignored.
- [ ] Row counts on the Power BI check page equal the export counts for all
      five tables.
- [ ] The README lists the rebuild steps in order, from the UCI download to
      opening the PBIP, including how to point Power BI at a new folder and a
      short-clone-path note.
- [ ] A clean clone, following only the README, rebuilds the same five row
      counts without signing in to Fabric (done by Shay; result pasted).
- [ ] The README contains the word "Fabric" only in a sentence describing
      something that ran in Fabric, with dates and "may no longer be live"
      (this now agrees with Shay's single template, whose ending is always
      included; Open question 16, decided 2026-11-09); if D did not run
      before the trial ended, the README body has no Fabric claims.
      File paths and folder names (`revenue-intelligence-fabric`, the
      proposed `fabric/` folder) are not counted as claims for this check;
      whether they imply one is Open question 12.
- [ ] Resume line (Addendum point 4): any resume line about this project may
      be shorter than the README's Fabric line, is never stronger, and does
      not imply ongoing or production use. None if D did not run before the
      trial ended.
- [ ] Every README claim about Fabric, Power BI, or licensing appears in the
      sources table with a source, or is removed.
- [ ] Every screenshot in the README has a recorded `chart-vision-qa` result.
- [ ] Fabric line only: the D run happened before the trial ended
      (~2027-01-07), with Lakehouse table row counts equal to the export
      counts; screenshots are dated. (Corrected 2026-11-09 per Addendum
      point 3: 2026-12-14 is not a deadline for this; it governs only the C
      revisit.)
- [ ] README Fabric line (Open question 16 note in the Addendum, 2026-11-09):
      the line follows Shay's single template exactly, "Gold tables loaded
      into a Fabric Lakehouse [with a PySpark notebook | using Load to
      tables] [and modeled in Fabric] on <date>; trial capacity, may no
      longer be live." First bracket = the load method that actually ran
      (Addendum point 2 approves the fallback). Second bracket only if a
      dated screenshot shows the Fabric semantic model (Fabric's default
      model, or one made with "New semantic model" if no default exists
      [U12][S7]) **with the star-schema relationships set** (Addendum point
      1). The ending is always included.
- [ ] Notebook route only: the notebook in the repo is the exact text that
      ran, with the run date recorded. If the upload fallback was used, the
      notebook carries the "Not run in Fabric" header (step 4).
- [ ] Fabric measures (Decision; Addendum point 5): measures exist on the
      Fabric side only if copied from the repo's DAX (reviewer compares
      them); no measure exists only in Fabric. If no repo DAX existed at run
      time, the Fabric model has no measures, and nothing (README, resume,
      screenshot captions) claims Fabric measures.
- [ ] Per decision: scribe has logged the Fabric run evidence (dated file in
      `docs/evidence/`).
- [ ] No published screenshot shows a "shopify" name (Open question 10,
      resolved 2026-11-09: current names are `online_retail_lakehouse` in
      `revenue-intelligence`).
- [ ] rai has no red findings.
- [ ] reviewer has marked every criterion; lead confirms all handoffs.

---

## Assumptions to confirm

- **Export location:** `data/processed/gold/`, not committed (standing
  decision). The `data/processed/` folder does not exist yet.
- **Per-table `COPY`, not `EXPORT DATABASE`:** so bronze and silver are not
  exported.
- **2026-12-14:** first proposed by lead as a gate for the Fabric line [J3].
  Per Addendum point 3, it governs only the C revisit; the Fabric line
  depends only on D having run before the trial ends.
- **PBIP name `revenue.pbip`** and notebook path
  `fabric/01_load_gold_to_delta.py`: proposals.
- **D's Fabric model:** per decision and Addendum point 5, any DAX is copied
  from the repo's DAX (none if no repo DAX exists at run time). Star-schema
  relationships are required only if the model is claimed (Addendum point
  1); whether the browser editor can set them, and a check page, is still
  unverified [U7] (same wording as D, Shay's step 1).
- **No Power BI, DAX, TMDL, or Fabric skill exists.** A small skill (PBIP
  layout, what to ignore, row-count checks, notebook load pattern) would help
  if Power BI work continues. Not created as part of this issue.
- **Who writes DAX later:** TMDL files are text, but editing them directly
  needs a Desktop restart [S5] and UTF-8 without BOM [N2]. Lead assumes
  agents draft measure text in a doc and Shay enters it in Desktop, unless
  Shay says agents may edit TMDL (Open question 7).
- **Effort levels** are lead's judgment [J2], not measured.

---

## Out of scope

- Building the gold tables (Step 3).
- Fixing existing Fabric wording in README, `sql/01`, `analysis/00`
  (separate commit, step 4, writer; Open question 3).
- The `.pbi` ignore rules themselves (already committed in 546e46e; this
  issue only checks them after the first save).
- DAX KPI measures and report pages beyond the row-count check page.
- Publishing to the Power BI service, sharing, or "publish to web" [U3].
- Renaming the project folder or branch.
- Porting `sql/01` to Spark SQL; any ETL in Fabric.

---

## Lead's recommendation

*Kept as the record. Shay decided 2026-11-09 (see Decision): Option D,
notebook load, with an addendum the same day. Points that differ from the
decision or addendum are marked "Per decision" or "Per Addendum".*

**Option D, notebook route, run as soon as Step 3 ships; then A as the
maintained model.** Upload + "Load to tables" is the fallback if the notebook
does not run within one working session [J4]. *Per Addendum point 2: the
fallback is approved, with its own README wording.*

Why:
1. **The trial window is the scarce resource, so Fabric goes first.** The
   trial works (SH2) and ends ~2027-01-07. The A part never expires. Doing
   the Fabric run right after Step 3 gives it the most slack before the
   trial ends (reviewer's "the order is backwards" point, which lead
   accepts). *Per Addendum point 3: the trial end, not 2026-12-14, is the
   deadline for the Fabric line.*
2. **The posting changes the value of real Fabric use.** "The job posting
   names Fabric in the core responsibilities." (SH4). A alone now leaves out
   something the role asks for [J1]. The Fabric rule still holds: claim only
   what ran, dated, "may no longer be live".
3. **D vs C.** Both end with A as the rebuildable core and one dated Fabric
   line. C waits for a stable model, pushing Fabric to the end of the window,
   and duplicates relationships and measures in Fabric. D runs Fabric early,
   keeps no model logic in Fabric, and needs no upkeep. Same honest README
   claim, less risk and less work [J1][J2]. *Per decision: any Fabric DAX
   is copied from the repo's DAX; the repo is the single source of truth.
   The Fabric side is not kept in step with A.*
4. **Notebook vs upload.** Both let the README say the tables "ran in
   Fabric". The notebook adds a reviewable repo file with explicit casts
   [S11][S12]. The code shows how the load was meant to work; proof of the
   run is still the dated screenshot and run date [J4]. Type problems also
   surface in a controlled place [U14]. Costs: one more agent file,
   an unverified import path [U13] (paste is the fallback), and a drift risk.
5. **Why not B alone:** largest rework, no rebuild path, and the main
   deliverable may disappear after the trial [S1][S2][S3, community].
6. **Why not A alone:** still the safest, and it is what ships if D never
   runs before the trial ends. But with Fabric in the posting's core responsibilities and the
   trial working, skipping a cheap, honest Fabric run gives up real value
   [J1].

---

## Open questions for Shay

1. **Trial status.** *Resolved 2026-11-09:* "Trial is active since
   2026-11-09 (the 11-08 "blocked" note predates the hotspot workaround)."
   Lakehouse exists (SH2).
2. **Which option.** *Decided 2026-11-09:* Option D, notebook load (see
   Decision). **Gate.** *Decided 2026-11-09, see Addendum (point 3):* the
   Fabric line appears only if D actually ran before the trial ends;
   2026-12-14 governs only the C revisit. Lead's earlier reading (that the
   decision accepted 2026-12-14 as a gate whose miss drops the Fabric line)
   was wrong and is withdrawn; the Summary is corrected. Original question: A, B, C, or D? If C or D, do
   you accept the gate date of 2026-12-14?
3. **Existing Fabric wording.** *Decided: fixed separately* (step 4, writer,
   separate commit), not in this issue. Pointer: README lines 1 and 3,
   `sql/01_clean_transactions.sql` line 5, `analysis/00_profile_raw.py`
   line 15 [R4][R5].
4. **The role.** *Resolved 2026-11-09:* "The job posting names Fabric in the
   core responsibilities." (SH4). Whether it also names Power BI is not
   recorded.
5. **Charts rule.** CLAUDE.md says "Only `viz` makes final charts", but under
   your split you build the Power BI visuals. Do you confirm an exception
   where you build them and viz only QAs screenshots?
6. **Publishing.** Will you publish anything to the Power BI service? A free
   license publishes only to My workspace and sharing needs a paid license
   [S6], so lead assumes no live link and uses screenshots.
7. **TMDL edits.** May agents edit TMDL files in `powerbi/` directly (then
   UTF-8 without BOM and CRLF apply [N2]), or only draft text for you to
   enter in Desktop?
8. **Git integration (B or D).** Do you want Fabric Git integration? It writes
   to GitHub [S9], so it would need your go-ahead each time. Lead does not
   recommend it for D (one-time run).
9. **Load method.** *Decided 2026-11-09:* notebook load (see Decision).
   Original question: upload + "Load to tables", or "a notebook-based load"?
   Lead recommended the notebook with upload as a timeboxed fallback (see
   Open question 14; fallback approved, Addendum point 2).
10. **"shopify" names.** *Resolved 2026-11-09:* see
    `docs/evidence/2026-11-09-fabric-lakehouse-check.md`, "Update 2026-11-09
    (after rename)". Original question: The workspace "shopify-revenue" and
    Lakehouse "shopify_revenue_lakehouse" don't match the data (UCI Online
    Retail II). Rename (or create a new, correctly named Lakehouse) before
    any screenshot is published? Whether renaming is possible is unverified
    [U15].
11. **PBIP name and clone path.** Accept `revenue.pbip` and a README note
    suggesting a short clone path?
12. **"fabric" in folder names (new).** If no Fabric run happens before the
    trial ends, is a project folder named `revenue-intelligence-fabric` plus
    a `fabric/` folder an implied Fabric claim? Options: rename the
    notebook folder (e.g. `notebooks/`), add a "not run" header, remove the
    notebook, or accept the names as-is. Your call. (The acceptance check
    does not count paths as claims.)
13. **Resume wording (new).** *Decided 2026-11-09, see Addendum (point 4):*
    shorter than the README line is allowed, never stronger, and no
    implication of ongoing or production use. Original question: Your rule
    covers "README/resume". Lead assumes
    any resume line must match D, point 4: dated, one-time, "may no longer be
    live", and absent if the gate is missed. Confirm? (Updated 2026-11-09:
    D, point 4 is now your README wording, which says "trial capacity, may
    no longer be live" but not "one-time". Lead assumes the resume line
    matches your wording.)
14. **Upload fallback (new, from the decision).** *Decided 2026-11-09, see
    Addendum (point 2):* approved, with the wording "...loaded into a Fabric
    Lakehouse using Load to tables on <date>." (Full wording now set by the
    Open question 16 template.) Original question: Your
    decision names the
    notebook load, and your README line says "with a PySpark notebook". If
    the notebook does not run, may Shay fall back to "Load to tables"? If
    yes, the README line would need new wording, because "with a PySpark
    notebook" would no longer be true. Lead treats the fallback as not
    approved until you say so.
15. **If no semantic-model screenshot (new, from the decision).** *Decided
    2026-11-09, see Addendum (point 1):* "modeled in Fabric" needs a dated
    screenshot of the semantic model with the star-schema relationships set;
    without it, the line ends at "...with a PySpark notebook on <date>."
    (Full wording now set by the Open question 16 template.)
    Original question: Your README line says "modeled in Fabric". If the run
    produces no dated screenshot of a semantic model, what should the line
    say instead? Lead will not shorten your sentence without you.
16. **Tail of the shortened lines (new, from the addendum).** *Decided
    2026-11-09, see Addendum note:* one template for every README variant,
    with the first bracket set by the load method that ran, "and modeled in
    Fabric" only with the relationships screenshot, and "; trial capacity,
    may no longer be live" always included (answers both (a) and (b)).
    Original question: Two small gaps
    lead will not fill without you: (a) Points 1 and 2 give lines that end
    "...on <date>." Does "; trial capacity, may no longer be live" still
    follow, as in your full sentence? The acceptance criterion on the word
    "Fabric" currently requires "may no longer be live". (b) If the upload
    fallback is used and a qualifying model screenshot exists, may the line
    read "...using Load to tables and modeled in Fabric on <date>; ..."?
    Until you answer, writer uses only the wording you gave.

---

## Claims and sources (R1)

Sources S1-S10 are from the coordinator's web search on 2026-11-09; S11-S13
and N1-N2 were supplied by the coordinator and reviewer on 2026-11-09. Their
summaries come from the search tool or the supplier, and claims here are
phrased no stronger than those summaries. Lead did not open the pages.
"Unverified" means no source was given; do not treat it as fact.

| ID | Claim used in this issue | Source | Status |
|---|---|---|---|
| S1 | Fabric trial lasts 60 days unless cancelled; at the end, non-Power BI Fabric items (notebooks, pipelines, lakehouse) stop working until the workspace is on a paid F or P capacity; content kept in OneLake for 7 days; can be reactivated by assigning a paid capacity | https://learn.microsoft.com/en-us/fabric/fundamentals/fabric-trial | Official doc (via search summary) |
| S2 | On cancel or delete, non-Power BI Fabric items are soft-deleted; restored if reassigned to a same-region capacity within 7 days | https://learn.microsoft.com/en-us/fabric/enterprise/fabric-close-end-cancel ; https://learn.microsoft.com/en-us/fabric/admin/capacity-settings | Official doc (via search summary) |
| S3 | After the window, items may be permanently unrecoverable; trial-end banner text quoted in B, point 2 | Microsoft Q&A threads 5873974 and 5563538 (https://learn.microsoft.com/en-us/answers/questions/5873974/... ; .../5563538/...; full URLs truncated in the coordinator's list) | **Community, not official** |
| S4 | Power Query Parquet connector reads local files, Azure Blob, and ADLS Gen2; in Desktop you give a path or file name | https://learn.microsoft.com/en-us/power-query/connectors/parquet | Official doc (via search summary) |
| S5 | Saving as PBIP exposes the semantic model as TMDL files for source control; report is PBIR; editing TMDL directly needs a Desktop restart | https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-tmdl-view ; https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset | Official doc (via search summary) |
| S5a | Whether TMDL is still a preview setting | Q&A AI answer only | **Unverified**; not used as fact |
| S6 | Free license publishes to My workspace only; other workspaces need Pro or PPU; sharing needs a paid license unless content is on Premium or Fabric F64+ | https://learn.microsoft.com/en-us/power-bi/fundamentals/end-user-license ; https://learn.microsoft.com/en-us/power-bi/consumer/end-user-features | Official doc (via search summary) |
| S7 | Upload small files via Lakehouse explorer into Files; "Load to tables" turns CSV or Parquet into Delta (V-order); no custom schema there (use a notebook for schema control); table names lowercase, letters, numbers, underscores; "New Power BI semantic model" from the Lakehouse ribbon | https://learn.microsoft.com/en-us/fabric/data-engineering/load-to-tables ; https://learn.microsoft.com/en-us/fabric/data-engineering/get-started-csv-upload | Official doc (via search summary) |
| S8 | Direct Lake reads Delta tables in OneLake; licensed only through Fabric capacity (F SKUs); guardrails by SKU (e.g. F2 to F8: 300M rows per table); Direct Lake on OneLake has no DirectQuery fallback | https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview | Official doc (via search summary). "A Direct Lake model would likely stop after the trial" is lead's inference, not stated in it |
| S9 | Fabric Git integration supports Azure DevOps and GitHub; Lakehouse metadata tracked, table data and Files not versioned; notebooks supported; semantic models supported with exceptions, partly preview; Direct Lake connection strings not auto-bound | https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration | Official doc (via search summary) |
| S10 | DuckDB `COPY table TO 'file.parquet' (FORMAT parquet)`; Snappy compression by default; `EXPORT DATABASE` can write all tables as Parquet; `COPY` overwrites silently | https://duckdb.org/docs/2.0/guides/file_formats/parquet_export ; https://duckdb.org/docs/current/sql/statements/copy | Official doc (via search summary) |
| S11 | A notebook reads Parquet from the Lakehouse Files area (`spark.read.parquet("Files/…")`) and writes a managed Delta table with `df.write.mode("overwrite").format("delta").saveAsTable("name")` | https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-notebook-load-data | Official doc (via coordinator summary) |
| S12 | `.option("overwriteSchema","true")` when the schema may change; cast columns on merge-field errors; lakehouses support only managed tables | https://learn.microsoft.com/en-us/fabric/data-engineering/troubleshoot-lakehouse | Official doc (via coordinator summary) |
| S13 | With Fabric Git integration, a PySpark notebook is stored as `notebook-content.py` in a `Name.Notebook/` folder (not .ipynb); cell outputs are not synced to git; easier to diff | https://learn.microsoft.com/en-us/fabric/data-engineering/notebook-source-control-deployment | Official doc (via coordinator summary) |
| N1 | Power BI Desktop is a free download; needs 64-bit Windows 10 or later, .NET 4.7.2+, WebView2, an AVX CPU; only the latest monthly version is supported; Windows Server not supported for Desktop use | https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop | Official doc (via reviewer summary). Replaces U1 |
| N2 | PBIP creates `.pbi/localSettings.json` (user/machine) and `.pbi/cache.abf` (local copy of model and data); Desktop writes its own `.gitignore` with those rules only if none exists; it opens a project without `cache.abf`; edited files must be UTF-8 without BOM; Desktop uses CRLF; Windows 260-char path limit can break saves | https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview ; https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset | Official doc (via reviewer summary). Replaces the `.pbi` part of U4 |
| R1 | `.gitignore` ignores `data/processed/` contents (line 33, also line 8), `data/raw/` (line 46), `data/duckdb/` (line 48); `**/.pbi/cache.abf` and `**/.pbi/localSettings.json` on lines 51-52 (comment on line 50), committed in 546e46e (2026-11-09) | `C:\repos\AgentTeam\analysis-workbench\.gitignore` | Repo file, read by lead. Commit and `git check-ignore` result (both `.pbi` files ignored, sample `.tmdl` not, gold Parquet ignored by line 33) per reviewer recheck |
| R2 | "Raw and processed data stay local" (existing rule; its client-privacy reason does not apply to this public dataset) | `team/decisions.md`, 2026-11-02 entry | Repo file, read by lead |
| SH5 | "the dataset is public; data stays out of git for size, binary files (.abf), and reproducibility (rebuild from the download + scripts). Note the free-text staff-name finding as the one privacy reason." | Shay, 2026-11-09 (relayed by coordinator) | Shay's statement; the reason Parquet and cache files stay out of git |
| R3 | Commit 7dd1424 subject: "Add bronze loader: raw CSV into local DuckDB (Fabric trial blocked; support ticket filed)" | `.git/logs/HEAD` line 10 | Repo file, read by lead. Superseded by SH2/SH3 on trial status |
| R4 | README claims Fabric (lines 1, 3); data source is UCI Online Retail II, CC BY 4.0 (line 10) | `README.md` | Repo file. The CC BY 4.0 license was not checked against the UCI page |
| R5 | Fabric wording in `sql/01_clean_transactions.sql` line 5 and `analysis/00_profile_raw.py` line 15 | Those files | Repo file, read by lead |
| R6 | About 1.0 million valid sale lines (1,003,343), so any line-level fact is far below 300M rows | Issue 001, Results (analysis/05 §10a) | Repo file; fact grain not set yet |
| R7 | No dependency file (`requirements.txt`, `pyproject.toml`, `environment.yml`) in the repo | Glob search by lead | Repo check |
| R8 | No Power BI, DAX, TMDL, or Fabric skill in `.claude/skills/` | Directory listing by lead | Repo check |
| R9 | No `.gitattributes` file in the repo | Glob search by lead, 2026-11-09 | Repo check |
| SH1 | Trials expire around 2027-01-07 | Shay's context | Shay's statement; consistent with S1 and SH2 |
| SH2 | Fabric portal screenshots, 2026-11-09. Current (second screenshot, 2:33 PM): app.fabric.microsoft.com; Lakehouse "online_retail_lakehouse" in workspace "revenue-intelligence"; "Trials activated: 59 days left"; empty Tables and Files; "New semantic model" appears enabled. Earlier (first screenshot, 2:19 PM): Lakehouse "shopify_revenue_lakehouse" in workspace "shopify-revenue", same trial banner, empty Tables and Files, "New semantic model" greyed out. Shay's note: "2026-11-09: workspace renamed to revenue-intelligence; Lakehouse recreated as online_retail_lakehouse (empty); new screenshot taken." | `docs/evidence/2026-11-09-fabric-lakehouse-check.md`, including section "Update 2026-11-09 (after rename)" (images not stored in repo) | Dated screenshot evidence, as recorded |
| SH6 | The first Lakehouse ("shopify_revenue_lakehouse") was deleted; a third screenshot shows the workspace with only online_retail_lakehouse and its SQL analytics endpoint | `docs/evidence/2026-11-09-fabric-lakehouse-check.md`, "Note on the first Lakehouse": Shay confirmed the deletion on 2026-11-09; the third screenshot shows only online_retail_lakehouse and its SQL analytics endpoint | Shay's statement and third screenshot, as recorded in the evidence file (image not stored in repo) |
| SH3 | "Trial is active since 2026-11-09 (the 11-08 "blocked" note predates the hotspot workaround)." | Shay, 2026-11-09 (also in SH2 file) | Shay's statement |
| SH4 | "The job posting names Fabric in the core responsibilities." | Shay, 2026-11-09 (also in SH2 file) | Shay's statement; posting not seen by lead |
| U1 | (Replaced by N1) | — | Closed |
| U2 | What happens at the Power BI (Pro) trial end vs the Fabric trial end | none | **Unverified** |
| U3 | Any "publish to web" option | none | **Unverified**; not used |
| U4 | Full PBIP folder layout (beyond the `.pbi` files in N2), path depth, and which files change when the model's source switches from Parquet to the Lakehouse | none | **Unverified**; checked after the first save |
| U5 | A Power Query parameter can hold the folder path and is saved in the PBIP | none | **Unverified** |
| U6 | A PBIR report keeps working when the model's source changes but names stay the same | none | **Unverified** |
| U7 | The Fabric browser model editor supports relationships, date table, and measures | none | **Unverified**. Now decides whether "modeled in Fabric" can be claimed (Addendum point 1) |
| U8 | Project uses DuckDB 2.0.0 | Coordinator, from earlier runs | **Unverified** by lead (no pinned versions in repo) |
| U9 | Exact menu and button names in Power BI Desktop and the Fabric portal, other than those named in S7 or seen in SH2 | none | **Unverified**; steps are approximate |
| U10 | Whether "New semantic model" from a Lakehouse creates a Direct Lake model by default; the trial capacity's SKU size | none | **Unverified** |
| U11 | Whether Power BI Desktop has a native DuckDB connector; Option A avoids the question by using Parquet | none | **Unverified**; not relied on |
| U12 | Whether Fabric creates a "default" semantic model automatically for a Lakehouse (SH2 shows only a "New semantic model" button) | none | **Unverified** |
| U13 | Whether an agent-written `.py` (or `.ipynb`) can be imported into Fabric without Git integration; the REST notebook definition reportedly supports an ipynb format | Coordinator note, no source page | **Unverified**; fallback is pasting cells |
| U14 | Whether DuckDB-written Parquet types (e.g. timestamps, decimals) load cleanly via "Load to tables" or Spark | none | **Unverified**; first run will show |
| U15 | Whether a Fabric Lakehouse or workspace can be renamed | Shay's note (SH2): the workspace was renamed; the Lakehouse was recreated, not renamed | Workspace rename: done, per Shay. Lakehouse rename: **unverified**, no longer needed |
| U16 | `core.autocrlf=true` in system git config | Coordinator | **Unverified** by lead |
| J1 | What a hiring manager for revenue intelligence / SaaS analytics roles values (point 5 of each option; recommendation) | none | **Lead's judgment**, not fact |
| J2 | Effort levels and task counts | none | **Lead's judgment**, not measured |
| J3 | Gate date 2026-12-14 | none | **Lead's choice**; per Shay (Addendum point 3, 2026-11-09) it governs only the C revisit, not the Fabric line |
| J4 | Prefer notebook over upload; one-session timebox before falling back | none | **Lead's judgment** (timebox). The fallback itself is approved by Shay (Addendum point 2) |
