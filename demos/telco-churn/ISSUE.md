# Demo issue: How long do telco customers stay? (Kaplan-Meier)

**Status:** Approved by Shay 2026-12-02. **Timing:** see `RUN_LOG.md`. Local copy of the GitHub issue.

## Goal
Show how long customers stay before churning (survival analysis), and whether
that differs by `Contract` and by `InternetService`. Descriptive only, no causal claims.
Deliver 2–3 QA'd charts and a 1-page report in `demos/telco-churn/`.

## Inputs and outputs
- Read-only input: `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv` (IBM sample via Kaggle; gitignored).
- Outputs: `DATA_NOTES.md`, `scripts/`, `data/processed/results/`, `figures/`, `README.md`, `REVIEW.md`, `RUN_LOG.md`, and `report/report.qmd` rendered to `report/report.docx` with Quarto.
- Note: Quarto was missing during the timed run, so the report was first delivered as `report/report.md`. After Shay installed Quarto, it was replaced by `report.qmd` and rendered.

## Agreed definitions
- Time = `tenure` (months). Event = `Churn` = "Yes". Current customers (`Churn` = "No") are right-censored at their tenure.
- Groups: every `Contract` value and every `InternetService` value, spelled as stored (data-intake confirms).
- Snapshot limitations, stated in the report: (a) `Churn` = "Yes" only covers customers who left in the last month, so earlier leavers are missing (left truncation); (b) `Contract` is the current contract, not the one at signup.

## Workstreams
1. **data-intake:** `data-profiler` → `DATA_NOTES.md`. Profile the file and report any data issues found.
2. **statistician:** `kaplan-meier-survival`. KM per group with 95% CIs, median tenure (or "not reached"), survival and number at risk at 12/24/48/60 months, n and events per group, multivariate log-rank test per factor. Save tables to `data/processed/results/`.
3. **viz:** `visualization-standards` + `chart-vision-qa`. KM by Contract, KM by InternetService, optional at-risk table or 12/24-month comparison.
4. **writer:** `report-standards`. 1 page: answer, evidence, caveats. Saved artifacts only.
5. **reviewer:** one full review at the end (re-run, trace every number, check the rendered `report.docx`). **rai:** light check.

## Done when
- [ ] Every report number traces to a saved results table.
- [ ] Each chart shows n and has a recorded QA pass.
- [ ] Report (1 page) states definitions, censoring, and both snapshot limitations above.
- [ ] `README.md` credits IBM Sample Datasets and the Kaggle page, and gives the rebuild command.
- [ ] Reviewer says "Ready to share"; rai has no 🔴. No commit until Shay approves.
