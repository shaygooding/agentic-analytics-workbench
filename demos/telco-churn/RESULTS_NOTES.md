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

## Effect sizes: Contract vs InternetService (issue #9)
statistician, 2026-12-02. Source: `effect_sizes.csv` (full precision; values below are rounded once, from the CSV, so a displayed difference can differ from the difference of displayed survivals by 0.1).

**Contract shows the larger marginal effect on every measure.** The survival gap between the extreme Contract groups is 1.8 to 2.0 times the gap between the extreme InternetService groups at each checkpoint, and the 95% CIs do not overlap at any checkpoint. The RMST to 72 months differs by 35.2 months across Contract groups versus 19.4 months across InternetService groups. These are descriptive, unadjusted associations, not causal effects.

| Month | Contract: Two year − Month-to-month, pp [95% CI] | InternetService: No − Fiber optic, pp [95% CI] |
|---|---|---|
| 12 | 29.7 [28.1, 31.2] | 15.1 [13.1, 17.1] |
| 24 | 41.4 [39.6, 43.2] | 22.5 [20.3, 24.7] |
| 48 | 59.8 [57.5, 62.2] | 33.7 [31.3, 36.2] |
| 60 | 68.9 [66.0, 71.8] | 38.7 [35.8, 41.5] |
| RMST to 72 (months) | 71.5 − 36.3 = **35.2** (no CI) | 66.5 − 47.0 = **19.4** (no CI) |

Group sizes: Two year n = 1,695; Month-to-month n = 3,875; No internet n = 1,526; Fiber optic n = 3,096. At 60 months the number at risk is 1,019 vs 127 (Contract) and 288 vs 665 (InternetService); at 72 months it is 343 vs 2 and 66 vs 163 (`at_risk_high`, `at_risk_low`).

**Method.**
- *Estimand:* for each factor, Δ(t) = Ŝ_high(t) − Ŝ_low(t), where Ŝ is the KM estimate and "high"/"low" are the groups with the highest and lowest Ŝ(t). The same pair is extreme at every t and for RMST (no curves cross; `curve_crossing_check.csv`), so each factor has one fixed contrast.
- *Uncertainty:* Greenwood variance on the linear scale, Var[Ŝ(t)] = Ŝ(t)² Σ_{t_j ≤ t} d_j / (n_j(n_j − d_j)); SE_Δ = √(SE_high² + SE_low²), assuming independence (justified: the groups are disjoint sets of customers); Wald 95% CI, Δ ± 1.96 SE_Δ.
- *RMST:* ∫₀⁷² Ŝ(t) dt via `lifelines.utils.restricted_mean_survival_time`; τ = 72 is within follow-up for every group (each has max tenure 72). **No CI is reported.** In lifelines 0.30.3, `return_variance=True` returns E[min(T, τ)²] − RMST², the variance of the restricted lifetime itself (for example, SD ≈ 26.8 months for Month-to-month), not the sampling variance of the RMST estimate. It also triggers `quad` integration warnings on the KM step function. Using it as a standard error would overstate uncertainty by roughly a factor of √n.
- *Checks (script Step 6c, all passed):* the Greenwood sum reproduces lifelines' log(−log) CIs at every checkpoint with Ŝ < 1 (tolerance 1e−9), so the SEs use the same variance as `km_summary.csv`; RMST equals the plain sum Ŝ(0) + … + Ŝ(71), which is exact because tenure is in whole months; a simple count confirms zero Two-year churners at tenure ≤ 24, so Ŝ = 100% at 12 and 24 months.

**Why rank by effect size, not χ².** The log-rank χ² measures the strength of evidence against equal hazard functions, not the size of a difference. It increases with the number of events and with group sizes and balance, and it aggregates observed-minus-expected events over all event times, so periods with many events dominate. Under the non-proportional hazards documented above, it does not correspond to any single effect magnitude. Comparing χ² across factors (2,352.9 vs 520.1) therefore conflates effect size with information. The standard approach is to rank by an interpretable effect measure on a stated scale, with its CI, such as an absolute survival difference at fixed horizons or an RMST difference. In this case both approaches give the same ranking, but only the effect sizes support the claim.

**Caveats.**
1. *Extreme-pair summary.* Δ summarises a factor's range. It ignores the middle group (One year, DSL), and the extremes are chosen from the data. The selection is unambiguous here because the curves never cross and the gaps are large relative to the SEs.
2. *Zero-event boundary.* Two-year Ŝ = 1 with SE = 0 at 12 and 24 months, so those CIs reflect Month-to-month uncertainty only. A rough rule-of-three bound on Two-year churn by month 24 (3 / 1,553 at risk, about 0.2 pp) is negligible relative to Δ. Linear-scale Wald intervals are also less accurate near 0 or 1 (Two year at 60 months: 98.6%). Neither issue changes the ranking.
3. *Multiplicity and dependence.* The ten CIs are unadjusted, per-comparison 95% intervals (estimation, not tests). Widening them to Bonferroni-adjusted intervals (z = 2.81 for 10 intervals) still leaves no overlap; for example, at 12 months the bounds are 27.5 (Contract lower) vs 17.9 (InternetService upper). Both factors' Δ come from the same 7,043 customers, so non-overlapping CIs are an informal comparison, not a test of Δ_Contract − Δ_InternetService. A customer-level bootstrap would provide that test, but the margin makes a reversal implausible.
4. *RMST tail.* The Month-to-month curve beyond 60 months rests on 127 to 2 customers at risk. The RMST point estimate is stable to this, because the tail spans few months, but its uncertainty is not quantified here.
5. *Interpretation.* These are marginal (unadjusted) associations. Contract and InternetService are correlated, and `Contract` is the current contract, which may partly be defined by having stayed (see Limitations 2). Left truncation (Limitation 1) applies equally. The ranking describes this snapshot. It does not show that changing either factor would change retention.

**Next steps.** writer: rank factors from `effect_sizes.csv` only. Do not cite χ² as a measure of size. If Shay wants an RMST CI or a formal between-factor contrast, add either the analytic Greenwood-type RMST variance (Klein & Moeschberger) or a seeded customer-level bootstrap; both are small additions to Step 6c.

## Limitations
1. **Left truncation:** `Churn` = "Yes" covers only customers who left in the last month, so earlier leavers are missing. The curves describe customers still active at the snapshot (plus last month's leavers), not every customer who ever signed up. Early survival is likely overstated. This claim comes from ISSUE.md and cannot be checked from the file.
2. **Current contract:** `Contract` is the contract today, not the one at signup. Customers who moved to a longer contract later count in that group for their whole tenure. This, and contract lock-in, may help explain why no two-year customer churned before month 25. The data can't separate the two. Contract groups may be partly defined by having already stayed.
3. **Thin tail:** past 60 months, the late estimates rest on few customers. At month 72, 2 month-to-month and 17 one-year customers are still observed (`km_curves.csv`, at_risk). The one-year drop at month 72 (64.4% to 56.8%) comes from 2 churns among 17 customers. Use 60 months as the last reliable checkpoint, and report at-risk counts.
4. KM ignores other factors. Contract and internet service overlap, so neither difference stands alone.

## Next steps
- viz: plot from `km_curves.csv` (already has at_risk, events, censored). Use `p_value_text` for display, and show at-risk counts.
- If Shay wants both factors together, the next step is a Cox model. It needs time-varying effects or stratification because of the non-proportional hazards above. It would still show association, not cause.
