# Results notes: how long telco customers stay (Kaplan-Meier)

statistician, 2026-12-02. Script: `scripts/02_km_survival.py`. Tables: `data/processed/results/`. Descriptive only, with no causal claims.

## Answer
How long customers stay differs a lot by contract type and by internet service. Month-to-month customers leave much sooner than one-year customers, and two-year customers stay longest. Fiber optic customers leave sooner than DSL customers, and customers with no internet service stay longest. Each difference is far larger than chance would explain. These results describe the snapshot. They do not show cause.

## Key numbers
Time = `tenure` in months (0 to 72). Survival = the estimated share of customers who have not yet churned (all 7,043 customers, IBM snapshot). Source: `km_summary.csv` unless noted.

- **All customers** (n = 7,043, 1,869 churned): 84.3% still with the company at 12 months (95% CI 83.4–85.2%) and 66.4% at 60 months (65.0–67.8%). The median was not reached within 72 months.
- **Month-to-month** (n = 3,875, 1,655 churned): median tenure 35 months (95% CI 32–38). 70.3% remain at 12 months and 29.7% at 60 months (26.9–32.5%; 127 still observed).
- **One year** (n = 1,473, 166 churned): 99.1% remain at 12 months and 83.2% at 60 months (80.1–85.9%). The median was not reached. The lower CI bound of 72 rests on only 17 customers observed at month 72.
- **Two year** (n = 1,695, 48 churned): 100% at 12 and 24 months (no churn before month 25) and 98.6% at 60 months (97.8–99.1%). The 100% has no real interval because the software gives 1.0 to 1.0 when there are zero events.
- **Fiber optic** (n = 3,096, 1,297 churned): median 65 months (60–67). 78.4% remain at 12 months and 51.8% at 60 months. **DSL** (n = 2,421, 459 churned): 86.8% and 76.1%. **No internet** (n = 1,526, 113 churned): 93.5% and 90.5%.
- **Log-rank tests** (`logrank_tests.csv`, 3 groups, 2 df): Contract χ² = 2,352.9, p < 1e-300. InternetService χ² = 520.1, p = 1.1e-113. All 6 pairwise tests are also significant after the Holm correction (largest Holm p = 3.2e-19, DSL vs No; `logrank_pairwise.csv`).
- **Cross-check:** KM survival at month 1 equals 1 − 380/7,032 = 0.9460, which matches a hand count.

## Censoring and ties
Current customers (`Churn` = "No", 5,174) are right-censored at their tenure. They count as observed up to that month and say nothing after it. Tenure is in whole months, so many customers share a month (ties). Standard KM counts all churns in a month together, and customers censored in that month are still counted as at risk for it. The 11 customers with tenure 0 are kept. None churned, so they do not change any curve. CIs use lifelines' default method (Greenwood variance on the log(−log) scale).

## Is the log-rank assumption reasonable?
**Partly.** No pair of curves crosses (`curve_crossing_check.csv`: 0 of 6 pairs). That means the direction of each difference holds at every month, so the tests are valid as tests of "any difference." However, hazards are **not** proportional (meaning the gap in churn rates between groups is not a steady multiple over time). Month-to-month customers churn 9.8 per 100 customer-months in month 1, but one-year and two-year customers have zero churn in month 1. By months 49–72 the rates are 2.70 vs 1.06 vs 0.19 (`churn_rate_by_period.csv`). So the log-rank χ² should not be read as one fixed size of effect. A test that gives more weight to early months (Wilcoxon) gives the same conclusion (`logrank_sensitivity.csv`: χ² = 1,857.0 and 355.2, both p < 1e-77).

## Limitations
1. **Left truncation:** `Churn` = "Yes" covers only customers who left in the last month, so earlier leavers are missing. The curves describe customers still active at the snapshot (plus last month's leavers), not every customer who ever signed up. Early survival is likely overstated. This claim comes from ISSUE.md and cannot be checked from the file.
2. **Current contract:** `Contract` is the contract today, not the one at signup. Customers who moved to a longer contract later count in that group for their whole tenure. This, and contract lock-in, may help explain why no two-year customer churned before month 25. The data can't separate the two. Contract groups may be partly defined by having already stayed.
3. **Thin tail:** past 60 months, the late estimates rest on few customers. At month 72, 2 month-to-month and 17 one-year customers are still observed (`km_curves.csv`, at_risk). The one-year drop at month 72 (64.4% to 56.8%) comes from 2 churns among 17 customers. Use 60 months as the last reliable checkpoint, and report at-risk counts.
4. KM ignores other factors. Contract and internet service overlap, so neither difference stands alone.

## Next steps
- viz: plot from `km_curves.csv` (already has at_risk, events, censored). Use `p_value_text` for display, and show at-risk counts.
- If Shay wants both factors together, the next step is a Cox model. It needs time-varying effects or stratification because of the non-proportional hazards above. It would still show association, not cause.
