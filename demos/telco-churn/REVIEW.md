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
