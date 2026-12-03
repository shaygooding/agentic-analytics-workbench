# Review: telco churn KM demo (issue #6)

reviewer, 2026-12-02. Full review (re-run, R1 trace, method, claims, charts). Ratings: **Verified** (checked by re-running or against the source), **Unverified** (plausible, not confirmed), **Contradicted** (evidence says wrong; blocks), **Needs investigation** (beyond this review).

## Verdict: Ready to share

No item is Contradicted. Every number in `report/report.md` and in both figure titles, subtitles and at-risk rows matches the saved results, and two independent checks reproduce them: a hand product-limit calculation and a hand log-rank calculation, both from the raw file. Before the report goes outside the team, I recommend the three Should-fix items. Shay decides on the 1-page length (Done-when 3).

## Re-run (step 1)

All three scripts ran with exit code 0, in the README order. I hashed every output before the run and compared after. `telco_clean.csv`, all 7 results CSVs and both PNGs are **byte-identical** to the saved copies. Library versions in `.venv` match the README (Python 3.12.10, lifelines 0.30.3, pandas 2.3.3, matplotlib 3.11.2, numpy 2.5.5, scipy 1.18.1). Verified.

## Must fix (blocks sharing)

None.

## Should fix

1. **"Are the differences real? ... says yes" overstates the test.** Where: report.md, Evidence, "Are the differences real?" and "Both p-values are far smaller than chance would produce." Why: the log-rank test only says the curves differ by more than chance in this sample. It cannot say the gap is free of the two snapshot biases. The current-contract bias in particular can create a contract gap by itself. "Smaller than chance would produce" is also loose wording. Suggested direction: "Differences this large would almost never happen by chance alone. The test does not remove the snapshot biases below." **Owner: writer.** (Unverified-strength claim; advisory, not blocking, because the caveats are in the same report.)
2. **The left-truncation caveat has the right direction but may understate the size.** Where: report.md, Caveats, first bullet ("likely overstates"). Direction check: earlier leavers are missing, so everyone in the file had to stay until the last month to be included. KM still counts them in the early risk sets, where they cannot churn. That pushes estimated churn rates down and survival up. So "overstates how long customers stay" is justified (Verified as reasoning). Size: taken literally, a one-month window means only customers at tenure k at the snapshot were really observed through month k. For example, 380 of the 613 customers at tenure 1 churned (62%; hand count from the raw file), while KM's month-1 drop is 380/7,032 = 5.4%. The real bias could therefore be large, not slight. A meeting audience will ask: "Can I quote 84% at 12 months?" Suggested direction: say the size is unknown and could be large; treat the levels as upper bounds and lean on the group ordering. **Owner: writer** (wording). Optional: **statistician** could put a number on it. (Needs investigation.)
3. **No 95% intervals in the report text or table.** Where: report.md, Evidence table and medians. The `kaplan-meier-survival` reporting checklist says "Estimates reported with 95% intervals". The intervals exist in `km_summary.csv` (for example, month-to-month median 35, CI 32 to 38; fiber optic 65, CI 60 to 67), and the charts show bands, but the report shows no numbers for them. At least give the two medians with their CIs, plus one sentence saying the bands are on the charts. **Owner: writer.**

## Nice to have

4. **The chart footers say "early survival is probably overstated". The report says survival overall.** KM multiplies month by month, so an early overstatement carries into every later month. Make the footers match the report. The fig1 footer could also carry the current-contract caveat, since that chart groups by contract. **Owner: viz.**
5. **TRACE.md cites notes for two derivable numbers.** "No two-year churn before month 25" is traced to RESULTS_NOTES.md; it can be traced to `km_curves.csv` (two year, first `events` > 0 at timeline 25). "72 months" is traced to DATA_NOTES.md; it can be traced to `km_summary.csv` `max_tenure`. Both values are correct (hand count). **Owner: writer.**
6. **Group events are missing from the report table.** It shows n per group but not churners per group (CLAUDE.md section 6, denominators). The counts are in `km_summary.csv` `events`. **Owner: writer.**
7. **No date window.** The file has no snapshot date. Say so once ("snapshot date not given in the file") to cover CLAUDE.md section 6. **Owner: writer.**
8. **README rebuild.** `pip install` is unpinned, so pin the listed versions. `03_charts.py` imports `shared/viz_utils.py` from the repo root, so note that the demo must run inside the repo. **Owner: lead.**
9. **ISSUE.md still names `report.qmd` and `report.docx`.** Record the Quarto fallback in ISSUE.md, not only in RUN_LOG.md. **Owner: lead.**
10. **RESULTS_NOTES.md wording.** It says the log-rank is "valid" because the curves do not cross. The test is valid either way; non-crossing makes it more powerful and easier to interpret. This is internal only and not in the report. **Owner: statistician.**

## Method check (kaplan-meier-survival skill)

| Item | Finding | Rating |
|---|---|---|
| Censoring direction | `churn_event` = 1 for Churn "Yes"; "No" right-censored at tenure (`01_clean.py`, `02_km_survival.py` fit_group) | Verified |
| Tenure 0 | 11 rows kept, 0 churned (raw hand count). They are in the risk set at t=0 only and do not change any curve. | Verified |
| Ties | lifelines counts all churns in a month together; censored customers that month stay at risk. Hand product-limit (risk set tenure >= t) matches. | Verified |
| CIs | lifelines default (Greenwood, log(-log)); 1.0 to 1.0 for two year correctly called "no real interval" (first two-year churn at month 25, hand count) | Verified |
| Log-rank | Hand multivariate log-rank: Contract chi-square 2,352.87, Internet 520.12, p = 1.14e-113, all matching `logrank_tests.csv` | Verified |
| Non-proportional hazards | Checked by curve crossing (0 of 6 pairs), rates by period, and a Wilcoxon sensitivity test. The report caveat "not one fixed effect size" is correct. | Verified |
| "Not reached" medians | Hand KM at 72 months: all 0.593, one year 0.568, two year 0.936, DSL 0.722, no internet 0.902, all above 0.5. Month-to-month first <= 0.5 at 35, fiber optic at 65. | Verified |
| Unequal follow-up / thin tail | At-risk counts shown; 60-month cutoff stated; one-year drop at 72 is 2 of 17 (hand: 0.6439 to 0.5681) | Verified |
| Causal language | None. "links (associations)", "do not show... causes" | Verified |
| Limitation (a) left truncation | Stated correctly, attributed to the issue (not checkable from file). Direction justified; size see Should fix 2. | Verified (direction) |
| Limitation (b) current contract | Stated correctly, including "may partly be defined by having already stayed" | Verified |

## R1 trace table

"Hand" = my independent recount from `data/raw/...csv` (scratchpad script, no lifelines for KM).

| Number (where) | Source | Check | Rating |
|---|---|---|---|
| 7,043 customers; 1,869 churned (report, fig subtitles) | km_summary.csv All, `n` `events` | hand: 7,043 / 1,869 | Verified |
| Group n: 3,875 / 1,473 / 1,695 / 2,421 / 3,096 / 1,526 (report, fig legends) | km_summary.csv `n` | hand match | Verified |
| All: 84 / 79 / 71 / 66% | km_summary `surv_*` .8432/.7887/.7088/.6644 | hand match | Verified |
| Month-to-month: 70 / 59 / 40 / 30% | .7031/.5859/.3973/.2972 | hand match | Verified |
| One year: 99 / 98 / 92 / 83% | .9908/.9783/.9165/.8318 | hand match | Verified |
| Two year: 100 / 100 / 99.6 / 99% | 1.0/1.0/.9957/.9862 | hand match; first event month 25 | Verified |
| DSL: 87 / 83 / 79 / 76% | .8681/.8311/.7851/.7614 | hand match | Verified |
| Fiber optic: 78 / 70 / 58 / 52% | .7842/.7017/.5805/.5182 | hand match | Verified |
| No internet: 94 / 93 / 92 / 90% | .9352/.9263/.9180/.9048 | hand match | Verified |
| All 28 at-risk counts in the report table | km_summary `at_risk_*` | hand (tenure >= month) match | Verified |
| Medians 35 (m2m), 65 (fiber), "not reached" x5 | km_summary `median_tenure_months` | hand match | Verified |
| Contract chi-square 2,353, p < 1e-300 (report, fig1) | logrank_tests.csv | hand 2,352.87, p underflows to 0 | Verified |
| Internet chi-square 520, p = 1.14e-113 (report, fig2) | logrank_tests.csv | hand 520.12, 1.14e-113 | Verified |
| "No one left before month 25" (report, fig1 note) | km_curves.csv (TRACE cites RESULTS_NOTES) | hand: first two-year churn at 25 | Verified |
| "1.0 to 1.0" interval | km_summary `surv_12m_ci_*` (two year) | read from file | Verified |
| Tenure to 72 months | km_summary `max_tenure`; DATA_NOTES | hand max 72 | Verified |
| fig1 title 30 / 83 / 99% at 5 years | km_summary `surv_60m` | as above | Verified |
| fig2 title 52 / 76 / 90% | km_summary `surv_60m` | as above | Verified |
| Fig at-risk rows at 36 months (680/921/1,450; 1,363/1,074/614) | km_curves.csv `at_risk` | read from file | Verified |
| Fig at-risk at 72 (2/17/343; 163/133/66) | km_curves.csv `at_risk` | hand match | Verified |
| "Month-to-month churn most in early months" (caveat) | churn_rate_by_period.csv (9.81 in month 1 vs 1.5 to 2.7 later) | read from file | Verified |
| "Overstates how long customers stay" | ISSUE.md premise + reasoning | direction verified; size not | Verified (direction); see SF2 |
| Kaggle URL (README, report) | kaggle.com/datasets/blastchar/telco-customer-churn | HTTP 200 | Verified |
| DATA_NOTES counts: 11 tenure-0, 613 at tenure 1 (380 churned), 362 at 72, 604 m2m tenure <= 1, 11 blank TotalCharges | raw file | hand match | Verified |

## Charts (step 5)

I opened both PNGs. Titles, subtitles, legend n, and the at-risk rows at 0/12/24/36/48/60/72 match the CSVs. The bands, the dotted checkpoints and the shaded tail past 60 months all render as QA_LOG.md describes. The two-year band note is accurate. The y-axis starts at 0. The curves agree with the report table. Verified. See Nice-to-have 4 on the footer wording.

## Format and length (step 6)

Quarto is not installed, so `report/report.md` is the deliverable (Shay's fallback). It has 646 words and a 7-row table, which fills about one page of text. With both figures inline it would print at about 2 pages. I estimated this because I could not render it (Unverified). Options: keep the figures as a second page, or keep one figure inline. **Shay decides.**

## Done-when criteria (ISSUE.md)

| Criterion | Result |
|---|---|
| Every report number traces to a saved results table | **Pass** (two TRACE rows cite notes, though the values are in results tables; Nice-to-have 5) |
| Each chart shows n and has a recorded QA pass | **Pass** (n in legends; QA_LOG PASS for fig1 and fig2) |
| Report (1 page) states definitions, censoring, both snapshot limitations | **Content pass; length not met as written** (about 2 pages with figures; Shay decides) |
| README credits IBM Sample Datasets and the Kaggle page, and gives the rebuild command | **Pass** (the 3 script commands re-run cleanly; venv and pip lines not re-run) |
| Reviewer "Ready to share"; rai no red findings; no commit until Shay approves | **Reviewer: Ready to share.** rai: not seen by me. No commit: `demos/` untracked at session start, and nothing committed by me. |

No commit message exists yet, so the R2 commit-message check is not applicable. Run it when git drafts one.

## Follow-up review (2026-12-02)

reviewer, 2026-12-02, after commit 616ec02. Three checks Shay asked for before the second commit. Nothing fixed or committed by me.

### Verdicts

| Part | Scope | Verdict |
|---|---|---|
| A | data-profiler script and SKILL.md (full review, re-run) | **Pass with should-fix items.** No Contradicted item. Telco checks Verified. |
| B | Rendered Word report (`report/report.docx`, via Word PDF export) | **Not ready.** Page 1 spills onto page 2, and two "page 2" references are wrong. Numbers all match. |
| C | Commit messages (616ec02 and the commit-2 draft) | **Not ready as drafted.** Two wording fixes and three missing items. 616ec02 is accurate apart from "1-page report". |

Overall: **Not ready** (Must fix B1, B2, C1).

### Must fix

- **B1. Page 1 does not fit on one page.** Where: rendered `report.docx` (4 pages: text p1-2, fig1 p3, fig2 p4). Page 1 ends after the Contract log-rank bullet. The Internet bullet, the "does not rule out" sentence, all 7 caveats and the data credit fall onto page 2: about 195 of 477 words, roughly 20 lines or 40% of a page. The word count is under the 500 target. The table eats the space: the narrow first and last columns wrap rows to 2-3 lines (16 table lines for 7 rows). What to cut (in order of payoff): (1) table: set column widths in the qmd so group names fit on one line, and move the two median CIs into the note under the table (saves about 8 lines); (2) put both log-rank results on one line with the "does not rule out" clause (about 3 lines); (3) drop the "99.6% is not rounded up" sentence, which TRACE.md already covers, and shorten "What we did" to two sentences (about 3 lines); (4) merge "Thin tail" with "The gap changes over time", and fold "Sample data" into the Data line (about 3 lines). If that is still short, a Quarto `reference-doc` with 0.75 in margins would finish the job. Or Shay can accept a 2-page text and the wording changes in C1. **Owner: writer** (Shay decides which).
- **B2. "Charts: page 2" is wrong.** Where: report.qmd, Evidence (first line); README.md, What's here ("page 1 text and table, page 2 charts"). The charts are on pages 3 and 4. Suggested wording: "Charts: see Figures", with no page number. **Owner: writer** (report.qmd), **lead** (README).
- **C1. The commit-2 draft overstates the page fit.** Where: scratchpad `commit2_msg.txt`, Report bullet ("page 1 trimmed to about 500 words"), and RUN_LOG.md, Follow-up (same words). Both imply a one-page page 1. Reword to match what ships after B1 (see the suggested message below). **Owner: git** (message), **lead** (RUN_LOG).

### Should fix

- **A1. The ID warning now fires on degenerate columns.** Removing `n_rows > 1` is fine for *withholding* values, which is the intended safe failure. But the shared `likely_id` flag also drives the warning text. Tested: a 1-row file flags every column as "likely an ID column" next to "only one value". A 0-row file flags every column too. A 100%-blank column and a column with one non-blank value also get "every value is unique, likely an ID". The all-blank case also fired before the change, so it is not new. Suggest: keep withholding with no minimum, and only add the ID *warning* when there are at least 2 non-blank values. **Owner: data-intake.**
- **A2. Repeated IDs and short free text still print when a column has 15 or fewer distinct values.** Such columns count as "category", so every value is listed in full. Tested on a 4-row file: a `customer_id` column with a repeated ID printed all three real-format IDs, and a `note` column printed "call me at 555-0101". This matches the decision as written ("every non-blank value unique"), so it is not a build error. But it is weaker than the wisdom entry ("Never let a profiling ... tool print real ID or free-text values"). Real files with more than 15 distinct values are withheld (Verified on telco). **Owner: rai** to judge the risk, then **data-intake** (e.g. withhold category values when the column name looks like an ID, or values match an ID pattern) or **scribe** (soften the wisdom wording).
- **A3. Integer ID columns still print min / median / mean / max.** For a whole-number key, min and max are real ID values. SKILL.md says identifier values are "never printed". **Owner: data-intake** (skip the stats line when `likely_id`), or say so in SKILL.md.
- **A4. decisions.md 2026-12-02 entry is slightly off from the build.** (a) "Category values ... stay" is not true when every category value is unique. The build withholds them, which is correct per rule 1. (b) "free-text columns in a dictionary that may be shared" reads as conditional. The build always withholds free text. Suggest: "Category value lists stay, except where every value is unique" and drop "in a dictionary that may be shared". The Status line's telco test is Verified. **Owner: scribe** (Shay approves wording).
- **A5. The committed data dictionary is stale.** `data_dictionary_WA_Fn-UseC_-Telco-Customer-Churn.md` (in 616ec02) was hand-edited. It still says `TotalCharges` "Missing: 0", 6,531 unique, and uses the old "withheld (identifier column; values not printed)" wording. A re-run with the new profiler differs on exactly those lines (TotalCharges 11 missing, 6,530 unique, new wording). Suggest regenerating it and adding it to commit 2, since commit 2 claims this fix. **Owner: data-intake.**
- **B3. Trim lost one plain-English gloss.** "We used Kaplan-Meier survival analysis" no longer explains the term. The old text had "estimated the share still with the company at each month". CLAUDE.md section 7 asks for a gloss. Smaller losses that are fine: "so neither difference stands alone" (One factor), and "cannot confirm this claim" (left truncation; the new wording still says the claim comes from the issue description). **Owner: writer.**
- **C2. Commit-2 draft is missing items.** It does not mention: TRACE.md now points at report.qmd; report.md is deleted (say "replace", not "convert"); the profiler summary table also uses blank-as-missing; the no-row-minimum choice; REVIEW.md (this section), if it goes in the commit. If A5 is done, add the data dictionary too. "chart-vision-qa re-run on fig1" is Unverified: QA_LOG.md says "Re-inspected fig1" and does not name the skill. Say "re-checked (QA_LOG.md)" unless viz confirms. **Owner: git.**

### Nice to have

- A6. A 0-row file prints "nan%" (existed before) and an in-memory or Excel column holding `None` can list `*(blank)*` twice in category counts. This does not happen with CSV (tested). **Owner: data-intake.**
- B4. Charts: titles, legends and curves are readable at 6.5 in. The at-risk numbers and the footer caveat are small (about 6-7 pt) but legible in the PDF. Each figure sits alone on a page with about 45% blank space. Two will not fit on one Letter page at this size, so this is fine. **Owner: viz** (optional: larger footer text).
- B5. ISSUE.md, Inputs and outputs: the edited Outputs sentence mixes the history into the file list ("...rendered after Shay installed Quarto, `README.md`, ..."). Split it into two sentences. **Owner: lead.**
- C3. 616ec02 says "a 1-page report". At that point report.md was about 646 words and the first review said the length was "not met as written; Shay decides". Local refs show no remote branch with 616ec02. Amending is Shay's call. Otherwise leave it, since commit 2 describes the current state. **Owner: Shay / git.**

### R1 trace table (this pass)

| Item | Source | How checked | Rating |
|---|---|---|---|
| Telco profile: 0 matches for `[0-9]{4}-[A-Z]{5}` | re-run of profile_data.py on raw CSV (scratchpad `profile_telco.md`) | grep count = 0 | Verified |
| `customerID`: "withheld (all values unique)" + ID warning | same | read output | Verified |
| `TotalCharges` 11 missing (11 whitespace-only, 0 empty); summary 0.2% | same; matches DATA_NOTES "11 blank TotalCharges" | read output | Verified |
| Edge: tiny CSV, numeric (int ID, float, int measure), NaN + blank + spaces | scratchpad `edge/` files | ran; outputs read | Verified (findings A1-A3, A6) |
| Report page layout: 4 pages; p1 282 words, p2 195 words; charts p3-p4 | Word PDF export, rendered with PyMuPDF in scratchpad (`page1-4.png`) | viewed images + text extract | Verified |
| Table values (all 7 rows x 4 checkpoints, at-risk, medians, CIs) | km_summary.csv | compared to report.qmd and PDF | Verified |
| Contract chi-square 2,353, p < 0.001 (report, fig1 subtitle) | logrank_tests.csv (2352.87; `p_value_text` "< 1e-300"); 03_charts.py override; TRACE.md row | read file + viewed fig1 | Verified, report and chart agree |
| Internet chi-square 520, p = 1.14e-113 (report, fig2) | logrank_tests.csv | read file + viewed fig2 | Verified |
| No two-year churn before month 25 | km_curves.csv, first Two year row with events > 0 is timeline 25 | re-queried | Verified |
| fig1 title 30/83/99%, fig2 52/76/90% | km_summary `surv_60m` | compared | Verified |
| "Charts: page 2" / README "page 2 charts" | rendered PDF | charts on p3-p4 | **Contradicted** (B2) |
| Commit-2 "page 1 trimmed to about 500 words" | PDF word counts (477 total, page 1 spills) | as above | **Contradicted as implied** (C1) |
| Commit-2 "chart-vision-qa re-run on fig1" | QA_LOG.md, fig1 p-value section | read | Unverified |
| 616ec02 "rai: all green" | team/rai/audit-trail.md, 2026-12-02 rows | read | Verified |
| 616ec02 "removing customer IDs from the data dictionary" | `git grep` on 616ec02 | 0 matches | Verified |
| Trailers and Refs/Closes | both messages | read | Verified (house trailer; Closes #6 / Refs #6) |
| `git status` matches intended file list | git status | compared | Verified. Untracked report.qmd/docx need adding and report.md's deletion needs staging. REVIEW.md (this edit) is not on the list. |

### Suggested commit-2 message (after B1 and B2 are fixed)

```
Issue 6 follow-up: Word report, profiler privacy fix, team lessons

- Report: replace report.md with report.qmd, rendered to report.docx
  with Quarto. Text trimmed so page 1 holds the answer, table, tests,
  caveats and data credit; each chart on its own page. TRACE.md now
  points at report.qmd.
- fig1: show the Contract log-rank p-value as "p < 0.001" (display
  only; the stored value is "< 1e-300"), matching the report. fig1
  re-checked (figures/QA_LOG.md).
- data-profiler skill: never print example values for columns where
  every non-blank value is unique (no row minimum) or for free text;
  they show "withheld (all values unique)" or "withheld (free text)".
  Blank and whitespace-only text cells count as missing, with the split
  reported, in the summary table and column details. Tested on the
  telco file: no customer-ID-shaped values; TotalCharges 11 missing.
- team/decisions.md: record the approved profiler decision.
- team/wisdom.md: five lessons from the issue 6 retro.
- README, ISSUE.md, RUN_LOG.md: updated for the Quarto render.
- REVIEW.md: follow-up review.

Refs #6

Co-Authored-By: Claude <noreply@anthropic.com>
```
If Shay accepts a 2-page text instead of B1, replace the second line of the Report bullet with "Text trimmed to about 480 words (runs onto page 2); charts on pages 3-4." If A5 is done, add "- Regenerate the telco data dictionary with the fixed profiler."

## Re-check (2026-12-02)

reviewer, last round, scoped to the follow-up findings. Nothing fixed or committed by me.

**Verdict: Ready to commit.** No Contradicted items remain. B1, B2, C1 are fixed; A1, A3, A4, A5, B3, B5, C2 are fixed.

| Item | Source | How checked | Rating |
|---|---|---|---|
| A1: ID warning only with 2+ non-blank values | `git diff` of profile_data.py; scratchpad `edge/v3/` re-runs | 1-row, 0-row, all-blank and one-value columns: no ID warning; values still withheld | Verified |
| A3: whole-number ID stats withheld | same (`num_id`, `order_id`, `k`) | read output | Verified |
| A5: dictionary regenerated | fresh profiler run on raw CSV vs `data_dictionary_WA_Fn-UseC_-Telco-Customer-Churn.md` | `diff`: identical; grep `[0-9]{4}-[A-Z]{5}`: 0 matches; TotalCharges 11 missing, 6,530 unique | Verified |
| B1: page 1 fits | scratchpad `report_render_v2.pdf` (3 pages), page images viewed | page 1 ends with the data credit (text bottom at 720 pt of 738 pt); figures on p2-p3 | Verified |
| Margins and font | PDF text positions; `reference.docx` and `report.docx` XML | 54 pt (0.75 in) margins; body Aptos 10 pt; readable in page image | Verified |
| Charts readable | page 2-3 images | titles, legends, at-risk rows legible; fig1 subtitle "p < 0.001" | Verified |
| Table (7 rows x 4 checkpoints, at-risk, medians) | km_summary.csv | compared every cell | Verified |
| Median CIs 32-38 and 60-67 (moved to note) | km_summary.csv `median_ci_lower/upper`; TRACE.md row | compared | Verified |
| Merged log-rank line: 2,353, p < 0.001; 520, p = 1.14e-113 | logrank_tests.csv; TRACE.md rows | compared | Verified |
| B2: no stray "page 2" references | grep report.qmd, README.md, ISSUE.md, RUN_LOG.md, TRACE.md | 0 page-number references to charts | Verified |
| B3: KM gloss restored | report.qmd, What we did | "estimates the share still staying at each month" | Verified |
| README: render command, reference.docx, page layout | README.md diff | read | Verified |
| ISSUE.md Outputs split (B5); RUN_LOG Follow-up (C1) | diffs | read; RUN_LOG says "page 1 fit checked in Word", consistent with the PDF | Verified |
| A4: decisions.md wording | team/decisions.md, 2026-12-02 entry | both suggested changes made | Verified |
| Commit-2 message | scratchpad `commit2_msg_final.txt` | each bullet checked against diffs and `git status` | Verified |

### Remaining items (none block)

- **A2 (Shay decides):** columns with 15 or fewer distinct values still list every value, so a repeated ID or a short note can print (re-tested: `orders.csv` still prints three ID-shaped values and "call me at 555-0101"). Owner: rai to judge, then data-intake or scribe.
- **Nice to have, new:** a whole-number ID column with any blank is read as decimal (`float64`), so it is not treated as an ID and its min/max print (tested: `edge/intnan.csv` prints 101 / 104). Owner: data-intake.
- **Nice to have:** an all-blank column says "withheld (all values unique)" though it has no values; a 0-row file still prints "nan%" (A6). Owner: data-intake.
- **Nice to have:** `report.docx` sets no page size, so Word uses the reader's default (Letter here); on A4 the page-1 fit was not checked. Owner: writer.
- C3 (616ec02 says "1-page report") stays Shay's call.

## Polish check (2026-12-02)
Light review for Shay: `report.qmd` / `report.docx`, both charts, and the diffs of README.md, TRACE.md and `scripts/03_charts.py`. No analysis re-run.

**Verdict: Not ready to commit.** Two small must-fix items. Both are one-line wording edits, with no number or data changes. Everything else checks out.

### Must fix
- **M1. Title is stronger than its evidence.** `report.qmd` title: "Contract type is **the strongest** sign of how long telco customers stay". Only two factors were tested, but "strongest" suggests contract beats every factor in the data (the file has about 20 columns). The body already says "the stronger sign", which is correct. Suggested title: "Contract type is a stronger sign than internet service of how long telco customers stay" (or "...the stronger of the two signs tested"). Owner: writer. (Rated ❌ under R1: a claim stronger than its source.)
- **M2. README layout facts are wrong.** In README.md, the Outputs paragraph says `reference.docx` gives "0.75in margins, 10pt". The rendered file has 1 in margins (`report.docx` pgMar = 1440 twips; the PDF images start at x = 72 pt) and Calibri 11 pt body text (PDF spans). Correct the line or drop it. Owner: writer.

### Should fix
- **S1. The p-value text is hard-coded with no guard.** `03_charts.py` now always prints `p < 0.001`, whatever the data says. That is true today (Contract 0.0 / "< 1e-300"; Internet 1.14e-113). But if the data changed, it could print a false p-value without any warning. Add a check that `p_value < 0.001` before using the fixed text. Owner: viz.
- **S2. Basis for "stronger sign".** The report bases this on chi-square 2,353 vs 520. The comparison is fair as evidence (same n, same 2 df). But chi-square measures how sure we are that the curves differ, not how big the gap is. The 60-month spreads support the same claim (29.7% to 98.6%, a 69-point spread, vs 51.8% to 90.5%, a 39-point spread). Advisory: the sentence could cite the spread as well. Owner: writer (optional).

### Nice to have
- A stale comment in `03_charts.py` still says "p_value_text is used, never the stored 0", but `p_value_text` is no longer used. Owner: viz.
- `report/report.pdf` is untracked. Shay should decide whether it is committed. The commit message below does not mention it.
- The fig2 legend label "No internet service (stored as "No")" is a data note in a client-facing chart. It is fine for a demo. Owner: viz (optional).

### Answers to the questions asked
- **Layout:** the PDF is 2 Letter pages (612 x 792 pt). Page 1 runs from the title through the data credit. Page 2 has "Figures" with Fig 1 and Fig 2 stacked, captions in italics, and all text legible. The images are not stretched: the placed boxes are 468 x 280.8 pt (ratio 1.667) and the embedded images are 1299 x 779 px (ratio 1.668). The footer reads "... Page 1" and "... Page 2".
- **"Associated with":** present in the Executive summary ("associated with ..., not shown to be caused by them") and in What's next ("association only"). There is no causal wording.
- **Limitations:** exactly 3 bullets (left truncation; current contract only; one factor at a time). The descriptive-use line is in Approach ("Results are descriptive only; do not use them to decide who gets offers or service.").
- **Internal notes:** a search of `report.qmd` found no "1.0 to 1.0", "issue description", "Licence" or TRACE pointer. These now live in README.md, under "Notes kept out of the report". That is fine for an internal README.

### R1 trace table (this pass)
| Item | Source | How checked | Rating |
|---|---|---|---|
| 7,043 customers, 1,869 churned | km_summary.csv All customers `n`, `events` | compared | ✅ Verified |
| Group n (3,875; 1,473; 1,695; 2,421; 3,096; 1,526) | km_summary.csv `n` | compared | ✅ Verified |
| All 28 table cells (7 rows x 12/24/48/60 m), one decimal each | km_summary.csv `surv_*m` x 100 | compared every cell, for example 0.9957 = 99.6, 0.9048 = 90.5 | ✅ Verified |
| Exec summary 70.3 / 99.1 / 100.0; 29.7 / 83.2 / 98.6; 51.8 / 76.1 / 90.5 | km_summary.csv `surv_12m`, `surv_60m` | compared | ✅ Verified |
| Medians 35 (CI 32 to 38), 65 (CI 60 to 67), others "not reached" | km_summary.csv `median_*` | compared | ✅ Verified |
| Month 72 longest tenure | km_summary.csv `max_tenure` | compared | ✅ Verified |
| Chi-square 2,353 and 520; "p < 0.001" in the report and both chart subtitles | logrank_tests.csv `test_statistic` 2352.87 / 520.12; `p_value` 0.0 / 1.14e-113 | compared; read in the PDF page 2 image | ✅ Verified |
| Fig 1 title 30% / 83% / 99%; Fig 2 title 52% / 76% / 90% | km_summary.csv `surv_60m` rounded | compared | ✅ Verified |
| At-risk rows in both charts (months 0 to 72) | km_curves.csv `at_risk`; km_summary.csv `at_risk_*m` | compared all 42 values | ✅ Verified |
| Fig 1 note "no one left before month 25" | km_curves.csv, Two year, first `events` > 0 at timeline 25 | computed | ✅ Verified |
| TRACE.md rows match the report text | TRACE.md vs report.qmd | read | ✅ Verified |
| Title "the strongest sign" | logrank_tests.csv (two factors only) | read | ❌ Contradicted (M1) |
| README "0.75in margins, 10pt" | report.docx XML; PDF spans | checked | ❌ Contradicted (M2) |
| Charts at 6.5 x 3.9 in, 300 dpi (QA_LOG) | fig1 PNG metadata | 1950 x 1170 px, 300 dpi | ✅ Verified |
| Commit-3 message | scratchpad `commit3_msg.txt` vs `git diff --stat` | each line checked | ✅ Verified |

## Table restyle check (2026-12-02)

Light check (reviewer, for Shay). Scope: Table 1 restyle and the rebuilt Findings section, numbers against saved results, the Word PDF layout, and a diff read of the report-standards skill, the new decisions entry and the new skill template. No analysis was re-run.

**Verdict: Ready to commit.** No must-fix items. Four should-fix items, all about the new skill rules and the worked example not fully agreeing. They do not touch any number.

### Must fix
- None.

### Should fix
- **S1. CI format: the rule and the worked example differ.** SKILL.md ("Report defaults", Tables) gives the example `12.3% [10.9, 13.8]`: square brackets with a comma. Table 1 shows `35 mo (32–38)`: round brackets with a dash. The table note calls them "brackets", which is fine in British usage. But the skill names `report.qmd` as its worked example, so later writers get two styles. Shay should pick one. Then either the skill example or Table 1 changes to match. Owner: scribe (skill) or writer (table).
- **S2. The table note does not meet the new table-note rule.** The skill says the note under a table gives the denominator, the date window and how missing data was treated. Table 1's note covers none of the three directly. The Customers column gives the denominators. "No snapshot date" and censoring appear only in Limitations and Approach. Suggested addition, about one line: "Out of all customers in each row; no snapshot date; current customers counted up to their tenure (censored)." Check that page 1 still fits. Owner: writer.
- **S3. Table text is 10 pt, but the rule says "never shrink text".** The new `Table` style in reference.docx sets `w:sz=20` (10 pt). The PDF confirms that all Table 1 text is Calibri 9.96 pt, while body text stays 11 pt. This seems to be Shay's own choice in the style, and body text does meet the rule. But the skill and the decisions entry say nothing about table text size. Shay decides: either record "table text 10 pt" as an allowed default, or set it to 11 pt. Owner: scribe (record) or Shay (template).
- **S4. "Keep out of the report: data sources" conflicts with the worked example.** The worked example ends with a data credit line ("Data: IBM Sample Datasets, via Kaggle ..."), and each figure caption names `km_curves.csv`. Neither breaks a CLAUDE.md honesty or privacy rule. Giving the data source supports honesty. But the skill wording would tell a future writer to remove the credit line. Suggest: "a one-line data credit is allowed; file names and method details go in the README." Owner: scribe.

### Nice to have
- "Same decimal places in every number in the table" literally conflicts with whole-month medians (35, 32–38) and with integer customer counts. Reword it to "same decimal places within each kind of number". Owner: scribe.
- The table's right rule ends about 5 pt past the 1-inch right margin (cell padding). It looks fine. No action needed unless Shay wants it flush.

### Numbers (question 1)
- **91.7% is correct.** One year at 48 months is stored as 0.9165 (`km_summary.csv`, `surv_48m`), which is exactly 91.65%. Rounded half up, that gives 91.7%. The full-precision value in `km_curves.csv` (One year, timeline 48) is 0.9165468..., which also gives 91.7% under any rounding rule. So 91.7% is right both ways. The earlier 91.6% came from binary float formatting: `'%.1f' % (0.9165*100)` gives 91.6, because 91.65 is stored as 91.6499.... **My earlier polish check passed 91.6% in error.** That value is in the already-committed 7de5302. This change corrects it.
- **Other cells:** I checked all 28 survival cells three ways: Decimal half-up from the stored 4-decimal value, float `%.1f`, and half-up from the full-precision `km_curves.csv` value. All 28 agree, except the One year 48-month cell above. One other stored value is an exact tie: Fiber optic 48 months, 0.5805. Both methods give 58.1% here, and the full-precision value is 0.58055, which also gives 58.1%. No other cell is affected.

### Layout (question 2)
- I rendered `report_render_v4.pdf` (2 Letter pages) to images and looked at both pages. Page 1 runs from the title through the data credit. Page 2 shows Figures 1 and 2 with captions, and the footer shows page numbers.
- Table 1 matches the request. It has grey top and bottom rules (7F7F7F, sz 8) and no vertical lines (`insideV` nil). The header is bold on a light fill (F2F2F2). Row lines are light (E3E3E3). Numbers are right-aligned. The "Contract" and "Internet service" label rows are italic. The All customers row is bold. No cell wraps. "Median tenure" and "No internet service" each fit on one line.
- Body text is Calibri 11 pt. Text starts at x = 72 pt and the page is 612 x 792 pt, so margins are 1 inch.

### Diff glance (question 3)
- SKILL.md: the new "Report defaults" match the list in the decisions entry: page, title, structure, keep-out list, byline, table rules, p-values, charts and template path. Nothing weakens the CLAUDE.md honesty rules. Caveats are still required, "associated with" is unchanged, and the keep-out list moves notes to the README rather than dropping them. On privacy, the no-names rule narrows to "people in the data" and allows the author byline. That is consistent with CLAUDE.md, and the decisions entry records it as Shay's call. See S1 to S4 for wording gaps.
- team/decisions.md: the new entry has Decision, Why, Source, Status and By, as in earlier entries. It cites files and sections, with no line numbers.
- `.claude/skills/report-standards/reference.docx` (untracked) is byte-identical to `demos/telco-churn/report/reference.docx` (MD5 d33d04c5964b4421bbb86605a2dae453 for both).
- report.docx text matches report.qmd paragraph by paragraph and cell by cell.

### R1 trace table (this pass)
| Item | Source | How checked | Rating |
|---|---|---|---|
| 7,043 customers; 1,869 churned | km_summary.csv All customers `n`, `events` | compared | ✅ Verified |
| Customers column (7,043; 3,875; 1,473; 1,695; 3,096; 2,421; 1,526) | km_summary.csv `n` | compared | ✅ Verified |
| All 28 survival cells, one decimal | km_summary.csv `surv_12m/24m/48m/60m` | Decimal half-up; float; full precision km_curves.csv | ✅ Verified |
| One year 48 mo = 91.7% (was 91.6%) | km_summary.csv 0.9165; km_curves.csv 0.91655 | as above | ✅ Verified |
| Exec summary 29.7 / 83.2 / 98.6; 51.8 / 76.1 | km_summary.csv `surv_60m` | compared | ✅ Verified |
| Medians 35 mo (32–38), 65 mo (60–67); others "Not reached" | km_summary.csv `median_tenure_months`, `median_ci_*` | compared | ✅ Verified |
| "Not reached ... by 72 months" | km_summary.csv `max_tenure` = 72 | compared | ✅ Verified |
| Log-rank 2,353 and 520; "p < 0.001" for both | logrank_tests.csv 2352.87 / 520.12; p 0.0 / 1.14e-113 | compared | ✅ Verified |
| TRACE.md rows match the new report text, including the 91.7% note | TRACE.md vs report.qmd | read | ✅ Verified |
| report.docx = report.qmd text | word/document.xml | extracted and compared | ✅ Verified |
| Body 11 pt, 1 in margins, table 10 pt | report_render_v4.pdf spans; reference.docx styles.xml | measured | ✅ Verified (S3 for 10 pt) |
| Skill template identical to the demo copy | MD5 | computed | ✅ Verified |
| Commit-4 message | scratchpad `commit4_msg.txt` vs `git status` | each line checked | ✅ Verified |

## Note check (2026-12-02)

Light check, reviewer. Scope: the shortened Table 1 note and Limitations bullet in `report/report.qmd`, page fit in `report_render_v5.pdf`, and the new 10 pt and round-once rules in `.claude/skills/report-standards/SKILL.md` and `team/wisdom.md`.

**Verdict: Not ready to commit.** One ❌ in the team docs (the rounding example uses the wrong value). The report itself is fine.

### Must fix
- **❌ M1. The round-once example quotes the wrong full-precision value.** SKILL.md ("Report defaults", Rounding) and wisdom.md (last entry) say 0.91655 was rounded to 0.9165. But `km_curves.csv` (One year, timeline 48, `survival`) stores 0.9165468041589897, not 0.91655. And 0.91655 rounded half up to 4 places would give 0.9166, not 0.9165, so the example reads as wrong to a careful reader. The mechanism is also incomplete. Rounding twice made an exact tie (91.65), and float formatting then rounded the tie down (0.9165 x 100 = 91.64999... in binary, so it shows 91.6). Rounded half up, 0.9165 would still give 91.7%. The rule itself is right: rounding 0.916547 once gives 91.7% under any method. Suggested wording: "0.916547 was stored as 0.9165, then rounded again for display; the tie 91.65 came out as 91.6% instead of 91.7%." Owner: scribe (SKILL.md, wisdom.md).

### Should fix
- **S1. The same wrong value is in TRACE.md and in my own earlier trace table.** TRACE.md (intro paragraph) says "0.91655 in `km_curves.csv`". The previous REVIEW.md pass (R1 trace table, the 91.7% row) repeats it. That was my error. The displayed 91.7% is still correct. Change both to 0.916547. Owner: writer (TRACE.md). The reviewer's earlier row stays as the record; this note corrects it.
- **S2. "Median CI" is an unexplained short form.** The old note spelled out "95% confidence interval (uncertainty range)". The new one says "Median CI: 95% range of uncertainty" and does not say the range is the numbers in parentheses. Suggest: "Brackets after a median: 95% confidence interval (range of uncertainty)." Owner: writer. Advisory.
- **S3. "The data has no snapshot date" no longer says why it matters.** In Limitations it sat next to left truncation. In the note it stands alone. It is still true and still on page 1, so no fact was lost. Optional: "...no snapshot date, so the date window is unknown." Owner: writer. Advisory.

### Checks
- **Note accuracy.** "Each row includes all customers in that group" is true. Each row's `n` in `km_summary.csv` is the full group: 3,875 + 1,473 + 1,695 = 7,043 and 2,421 + 3,096 + 1,526 = 7,043. KM uses every customer, with current ones censored (Approach). The note now covers the denominator and the date window, which closes earlier item S2 in part. Censoring is in Approach, not the note.
- **Nothing factual lost from page 1.** Diff: "Kaplan-Meier estimates" was removed from the note (Approach still says it). "contract p < 0.001; internet service p < 0.001" became "p < 0.001 for both factors" (same). "No snapshot date" moved from Limitations to the note (kept once). "Thin data past 60 months" is kept.
- **Numbers vs TRACE.md.** No number changed in this diff. All table and summary numbers still match `km_summary.csv` and the TRACE.md rows. The TRACE row "No snapshot date in the file" (DATA_NOTES.md, Dates) still holds.
- **Page fit.** `report_render_v5.pdf` has 2 pages. Page 1 runs from the title to the data credit line. Page 2 has the figures. The note is Calibri Italic **11 pt** (not 10 pt) and reads clearly. Table cells are 10 pt. Both meet the new rule.
- **10 pt rule.** The wording in SKILL.md (Report defaults, Page, and Final-file checks) matches the requested text and closes earlier item S3.

### R1 trace table (this pass)
| Item | Source | How checked | Rating |
|---|---|---|---|
| Row denominators 7,043; 3,875; 1,473; 1,695; 3,096; 2,421; 1,526 | km_summary.csv `n` | read, summed per factor | ✅ Verified |
| "Each row includes all customers in that group" | km_summary.csv `n`, `events`, `censored` | n = events + censored per row | ✅ Verified |
| "The data has no snapshot date" | DATA_NOTES.md, Dates | read | ✅ Verified |
| "Log-rank p < 0.001 for both factors" | logrank_tests.csv p 0.0 / 1.14e-113 | from earlier pass; no change | ✅ Verified |
| "under half left by 72 months" | km_summary.csv `max_tenure` 72 | read | ✅ Verified |
| Page 1 ends at data credit; 2 pages | report_render_v5.pdf | rendered page 1 to image; page count | ✅ Verified |
| Note font size | report_render_v5.pdf spans | measured: 11.0 pt | ✅ Verified |
| One year 48 mo full precision = 0.91655 (SKILL.md, wisdom.md, TRACE.md) | km_curves.csv: 0.9165468041589897 | read | ❌ Contradicted |
| 91.6% came from float formatting of the tie 91.65 | Python: 0.9165*100 = 91.64999999999999, round(...,1) = 91.6 | re-run | ✅ Verified |
| Rounding once from full precision gives 91.7% | round(91.65468..., 1) = 91.7 | re-run | ✅ Verified |

## Issue #9 review (2026-12-02)

Full review, reviewer. Scope: the reader-setting standard (report-standards, visualization-standards, kaplan-meier-survival, issue-scoping, writer.md, CLAUDE.md section 7, team/decisions.md), the new `effect_sizes.csv` (scripts/02_km_survival.py, RESULTS_NOTES.md), chart text (scripts/03_charts.py, fig1, fig2, QA_LOG.md), and the report (report.qmd, TRACE.md, reference.docx). Reviewed render: `report/report_new.docx` and its Word PDF export `report_render_v6.pdf` (scratchpad), both from the current report.qmd.

**Verdict: Not ready to commit.** Four ❌ items. The analysis is sound and fully reproduced; the blockers are a stale deliverable, one chart gloss, one wrong recommendation, and one regressed trace value.

### Must fix
- **❌ M1. The tracked `report/report.docx` is stale.** It was written at 20:58, before the last report.qmd edit (21:13). Its text differs from report.qmd (e.g. its executive summary still says "contract type shows the largest tenure gap ... These differences are associated with group membership, not shown to be causal ..."). Only `report_new.docx` matches report.qmd. Committing now would ship a report that nobody reviewed. Fix: Shay closes Word, writer re-renders `report.docx` from report.qmd (after M2 and M3), and confirms page 1 still ends at the data credit. Owner: writer.
- **❌ M2. Bracketed gloss on both charts.** The shaded-tail label reads "Sparse tail (small number at risk)" (scripts/03_charts.py, thin-tail label; visible in fig1 and fig2). That is a bracketed plain-language explanation, which the standard rules out. Suggest "Sparse tail" or "n at risk < 130" style wording from the data. Re-run chart-vision-qa and update QA_LOG.md. Owner: viz.
- **❌ M3. "What's next" is narrower than its source and, as written, would not work.** report.qmd says "Cox model with both factors, stratified given non-proportional hazards". RESULTS_NOTES.md (Next steps) says the model "needs time-varying effects or stratification". Stratifying on a factor removes its coefficient, so a Cox model stratified on both factors estimates neither. Suggest: "Cox model with both factors, allowing time-varying effects for non-proportional hazards; association only." Owner: writer (statistician to confirm wording).
- **❌ M4. TRACE.md quotes the wrong full-precision value again.** The intro says One year at 48 months "is 0.91655". The stored value is 0.9165468 (km_curves.csv, One year, timeline 48), which the Note check (M1, S1) already corrected to 0.916547 in SKILL.md. Owner: writer.

### Should fix
- **S1. RMST differences have no CI and the report does not say so.** Findings give 35.2 and 19.4 months with no interval, while the KM skill checklist asks for 95% intervals. The statistician's reason holds (see checks), but the gap should be stated or closed. For reference only, the Klein and Moeschberger analytic variance gives 35.2 (34.1–36.4) and 19.4 (18.0–20.9) in my scratchpad check (`verify_effects.py`); this is not a reviewed result. Owner: statistician decides; writer states "no CI" or uses the new CI.
- **S2. The shared template still centres the title.** `.claude/skills/report-standards/reference.docx` has Title `w:jc="center"`; the demo copy is `left`. The skill now says "left-aligned" and points new reports at the shared template, so the next report will break the rule. Copy the demo Title style into the shared template. Owner: writer.
- **S3. Two plain-language phrasings remain in a technical deliverable.** Table 1 caption "Share of customers still with the company, by months as a customer" (charts say "Survival (%)", "Tenure (months)"); chart footer "survival likely overstated (left truncation)" puts the term in brackets after the plain phrase. Suggest "Table 1. Kaplan-Meier survival by tenure" and "Left truncation: survival likely overstated." Owners: writer (caption), viz (footer).
- **S4. Effect-size caveats not carried into the report.** RESULTS_NOTES.md (Effect sizes, Caveats 1 and 3): the contrast is the extreme pair chosen from the data, and non-overlapping CIs are an informal comparison, not a test of the difference between factors. Also, the internet-service contrast uses "No internet service", i.e. customers without the product; fiber optic vs DSL is 24.3 points at 60 months (76.14 − 51.82, km_curves.csv). The ranking still holds on every contrast, so this is a caveat, not an error. One short Limitations clause would do. Owner: writer.
- **S5. "Largest" with two factors.** Title, executive summary and Finding 1 say "largest"; only two factors are compared, so "larger" is accurate. "Tenure gap" is also less precise than "survival gap" for this reader setting. Owner: writer. Advisory.

### Nice to have
- N1. Table 1 note says "95% CIs in brackets"; the table uses parentheses. Owner: writer.
- N2. Fig 2 title contrasts fiber optic with DSL; the report's effect size contrasts no internet with fiber optic. Not wrong, but the two read differently. Owner: viz.
- N3. Chart titles take 60-month survival from `km_summary.csv` (4 decimals), not full precision. No displayed value changes (30, 83, 99, 52, 76, 90 either way), but it does not follow the round-once rule. Owner: viz.
- N4. RESULTS_NOTES.md says the lifelines SD overstates the SE "by roughly a factor of √n". For Month-to-month the ratio is 26.8 / 0.56 = 48, against √3,875 = 62 (censoring). "By a factor of about 50" is exact. Owner: statistician.
- N5. QA_LOG.md (issue 9 entry) says "Report not re-rendered"; TRACE.md says "At-risk counts are not in the report" although the embedded charts show them. Owner: viz, writer.
- N6. The inbox proposal (statistician-rank-by-effect-size.md) largely repeats the new decisions.md entry. scribe should merge only the lifelines RMST-variance note, once Shay approves. Owner: scribe.

### Checks
- **Re-run.** Ran the HEAD version of 02_km_survival.py, then the new one, then 03_charts.py (PYTHONIOENCODING=utf-8). All 8 results CSVs and both PNGs are byte-identical to the files under review (MD5). The 7 earlier tables are identical between the old and new script. Step 6c checks pass; the same extreme pair holds at every measure.
- **Independent recompute** (`verify_effects.py`, scratchpad; KM and Greenwood written in numpy from the raw CSV, no lifelines): every value in all 10 rows of `effect_sizes.csv` (survival, differences, CIs, at-risk, RMST) matches to at least 1e-8.
- **lifelines RMST variance claim.** `restricted_mean_survival_time(..., return_variance=True)` returns 718.60 for Month-to-month. Var[min(T, 72)] computed directly from the KM step function is 718.51 (difference from quad integration; 1 IntegrationWarning). The analytic sampling SE of the RMST estimate is 0.56 months. The statistician is right: the lifelines value is the variance of the restricted lifetime, not of the estimator.
- **No glosses (item 3).** Report body: none found. "restricted mean survival time (RMST)" is an abbreviation, not a gloss. Charts: M2 and S3.
- **Association only (item 4).** Report: "These are associations only, not a basis for offers or service decisions." Charts: "Descriptive only." No causal verbs found. Ranking rests on effect sizes; χ² appears only after the comparison in each finding and in chart subtitles. ✅
- **Layout (item 5).** report_render_v6.pdf: 2 pages; page 1 runs from the title to the data credit; title short, left-aligned (reference.docx Title `jc=left`) and finding-first; each finding opens with a bold takeaway followed by the numbers. ✅ (for the reviewed render; see M1)
- **Public wording (item 6).** Issue #9 body, report-standards, visualization-standards, kaplan-meier-survival, issue-scoping, writer.md, CLAUDE.md section 7 and the new decisions.md entry describe only the two reader settings. None quotes or describes earlier wording. ✅ Residual "plain-English" in modeler.md (Output), statistician.md and CLAUDE.md section 5 refers to internal notes and code comments, not deliverables; out of scope.
- **decisions.md status** "Approved 2026-12-02 ... By: Shay": ⚠️ Unverified from the repo; the issue is authored by Shay.

### R1 trace table
| Number or claim | Where shown | Source | How checked | Rating |
|---|---|---|---|---|
| 7,043 customers; 1,869 churned | Exec summary | km_summary.csv All customers `n`, `events`; raw CSV | read; recount from raw | ✅ Verified |
| 98.6% two year, 29.7% month-to-month at 60 mo | Exec summary; Table 1 | effect_sizes.csv Contract 60 `value_high` 98.620, `value_low` 29.716 | recomputed from raw | ✅ Verified |
| Difference 68.9 points, 95% CI 66.0–71.8 | Exec summary; Finding 1 | effect_sizes.csv Contract 60: 68.904, 66.021, 71.788 | recomputed (Greenwood, Wald) | ✅ Verified |
| 38.7 points (35.8–41.5) | Exec summary; Finding 2 | effect_sizes.csv InternetService 60: 38.663, 35.824, 41.502 | recomputed | ✅ Verified |
| RMST difference 35.2 months | Finding 1 | effect_sizes.csv Contract RMST 35.242 (71.540 − 36.298) | recomputed as monthly KM sum | ✅ Verified |
| RMST difference 19.4 months | Finding 2 | effect_sizes.csv InternetService RMST 19.420 (66.460 − 47.040) | recomputed | ✅ Verified |
| Log-rank χ² = 2,353 and 520, p < 0.001 | Findings; fig1, fig2 subtitles | logrank_tests.csv 2352.87, 520.12; p 0.0, 1.14e-113 | read | ✅ Verified |
| Contract ranked above internet service | Title; Findings | effect_sizes.csv: larger at every month and RMST; CIs disjoint | recomputed | ✅ Verified |
| Table 1 customers 3,875 / 1,473 / 1,695 / 3,096 / 2,421 / 1,526 | Table 1; chart legends | km_summary.csv `n` | read; sums to 7,043 per factor | ✅ Verified |
| Table 1 survival cells (28 cells) | Table 1 | km_curves.csv `survival` at 12/24/48/60 | each rounded once and compared | ✅ Verified |
| Medians 35 mo (32–38), 65 mo (60–67); others not reached | Table 1 | km_summary.csv `median_*` | read | ✅ Verified |
| "fewer than half left by 72 months" | Table 1 note | km_summary.csv `max_tenure` 72 | read | ✅ Verified |
| Right-censoring of Churn = "No" | Approach | RESULTS_NOTES.md; script Definitions | read | ✅ Verified |
| Left truncation; survival levels likely upper bounds | Limitations; chart footer | RESULTS_NOTES.md Limitations 1 (from ISSUE.md; not checkable from the file) | read | ⚠️ Unverified (source itself says so) |
| Groups may reflect survival to date | Limitations | RESULTS_NOTES.md Limitations 2 | read | ✅ Verified |
| Data thin past 60 months | Limitations; chart shading | km_curves.csv at-risk at 72: 2 (month-to-month) to 343 | read | ✅ Verified |
| "Cox model ... stratified given non-proportional hazards" | What's next | RESULTS_NOTES.md Next steps: "time-varying effects or stratification" | read | ❌ Contradicted (M3) |
| Fig1 title 30% / 83% / 99% | fig1 | km_summary.csv `surv_60m` 0.2972, 0.8318, 0.9862 (km_curves 0.297158, 0.831826, 0.986200) | read | ✅ Verified |
| Fig2 title 52% / 76% / 90% | fig2 | km_summary.csv `surv_60m` 0.5182, 0.7614, 0.9048 | read | ✅ Verified |
| "Two year: no events through month 24" | fig1 annotation | raw CSV: first two-year churn at tenure 25 | recounted | ✅ Verified |
| N = 7,043; tenure 0–72 | fig1, fig2 subtitles | logrank_tests.csv `n`; km_summary.csv `max_tenure` | read | ✅ Verified |
| At-risk rows at 0, 36, 72 (e.g. 680, 921, 1,450; 2, 17, 343; 1,363, 1,074, 614; 163, 133, 66) | fig1, fig2 | km_curves.csv `at_risk` | read | ✅ Verified |
| One year 48 mo full precision "0.91655" | TRACE.md intro | km_curves.csv 0.9165468 | read | ❌ Contradicted (M4) |
| lifelines `return_variance` is Var[min(T, 72)], not estimator variance | RESULTS_NOTES.md; script | direct computation: 718.51 vs lifelines 718.60; sampling SE 0.56 | re-run | ✅ Verified |
| CIs do not overlap; ratio 1.8 to 2.0; Bonferroni z = 2.81; bounds 27.5 vs 17.9 | RESULTS_NOTES.md | effect_sizes.csv | recomputed: ratios 1.77–1.97; z 2.807; 27.47 vs 17.91 | ✅ Verified |
| "roughly a factor of √n" | RESULTS_NOTES.md | 26.8 / 0.56 = 48 vs √3,875 = 62 | computed | ⚠️ Loose (N4) |
| Page 1 fits through data credit | report_render_v6.pdf | rendered page 1 to image | viewed | ✅ Verified |
| report.docx matches report.qmd | report/report.docx | word/document.xml text extracted | compared | ❌ Contradicted (M1) |

### Commit
Draft message: scratchpad `commit_issue9_msg.txt` (describes only the new standard; ends "Closes #9" and the Claude trailer). It assumes M1–M4 are fixed; recheck it against the final diff.

Files for the commit: `.claude/agents/writer.md`, `.claude/skills/issue-scoping/SKILL.md`, `.claude/skills/kaplan-meier-survival/SKILL.md`, `.claude/skills/report-standards/SKILL.md`, `.claude/skills/visualization-standards/SKILL.md` (and `.claude/skills/report-standards/reference.docx` if S2 is done), `CLAUDE.md`, `team/decisions.md`, `demos/telco-churn/RESULTS_NOTES.md`, `demos/telco-churn/REVIEW.md`, `demos/telco-churn/scripts/02_km_survival.py`, `demos/telco-churn/scripts/03_charts.py`, `demos/telco-churn/figures/fig1_km_by_contract.png`, `demos/telco-churn/figures/fig2_km_by_internet.png`, `demos/telco-churn/figures/QA_LOG.md`, `demos/telco-churn/report/report.qmd`, `demos/telco-churn/report/report.docx` (after the M1 re-render), `demos/telco-churn/report/reference.docx`, `demos/telco-churn/report/TRACE.md`.

Exclude: `report/report_new.docx`, `report/report.pdf`, `report/.gitignore`, `team/decisions/inbox/statistician-rank-by-effect-size.md` (pending Shay). `effect_sizes.csv` is gitignored (`**/data/processed/*`) and is rebuilt by the script.
