# Number trace for report.qmd
Files are in `data/processed/results/`. Survival percents in Table 1 are the stored proportions x 100, shown to one decimal and rounded once from full precision (`km_curves.csv` `survival`; One year at 48 months is 0.916547 in `km_curves.csv` (0.9165 in `km_summary.csv`) and shown as 91.7%). Two year at 12 and 24 months is exactly 1.0, shown as 100.0%. Effect-size values are rounded once from `effect_sizes.csv`. At-risk counts are not in the report text; they appear in the figures.

| Number in report | Source file | Column or location |
|---|---|---|
| 7,043 customers; 1,869 churned | `km_summary.csv`, row "All customers" | `n`, `events` |
| Customers column: 3,875; 1,473; 1,695; 2,421; 3,096; 1,526 | `km_summary.csv` | `n` |
| Table 1 survival cells at 12, 24, 48, 60 months | `km_summary.csv` (full precision in `km_curves.csv`) | `surv_12m`, `surv_24m`, `surv_48m`, `surv_60m` |
| Median 35 mo (32–38) month-to-month; 65 mo (60–67) fiber optic; "Not reached" elsewhere; 72-month limit | `km_summary.csv` | `median_tenure_months`, `median_ci_lower`, `median_ci_upper`, `max_tenure` |
| 98.6% (two year) and 29.7% (month-to-month) at 60 months; 68.9 points | `effect_sizes.csv`, row Contract / KM survival difference / month 60 | `value_high` 98.62, `value_low` 29.72, `difference` 68.904 |
| 95% CI 66.0–71.8 (Contract, 60 months) | `effect_sizes.csv`, same row | `ci_lower` 66.021, `ci_upper` 71.788 |
| 38.7 points, 95% CI 35.8–41.5 (no internet vs fiber optic, 60 months) | `effect_sizes.csv`, row InternetService / KM survival difference / month 60 | `difference` 38.663, `ci_lower` 35.824, `ci_upper` 41.502 |
| RMST difference to 72 months: 35.2 months (Contract), 19.4 months (InternetService) | `effect_sizes.csv`, rows "RMST difference", month 72 | `difference` 35.242, 19.420 (no CI stored) |
| Effects contrast highest- vs lowest-surviving group; RMST has no CI | `effect_sizes.csv` | `group_high`, `group_low`; `ci_method` for RMST rows is "none" |
| Log-rank chi-square 2,353 (Contract) and 520 (InternetService); both shown as p < 0.001 | `logrank_tests.csv` | `test_statistic`; stored `p_value_text` is "< 1e-300" and "1.14e-113", displayed as "< 0.001" |
| Contract ranked above internet service | `effect_sizes.csv` | `difference` at month 60 (68.9 vs 38.7 points) and at month 72 RMST (35.2 vs 19.4 months); not from chi-square |
| No snapshot date; thin data past 60 months; hazards not proportional; left truncation; current contract | `DATA_NOTES.md` (Dates, issues 7 and 8); `RESULTS_NOTES.md` (Limitations; log-rank assumption) | note text |
| Cox model with time-varying contract effects as next step | `RESULTS_NOTES.md`, Next steps | note text |
