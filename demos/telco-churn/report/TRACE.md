# Number trace for report.qmd
Files are in `data/processed/results/` unless noted. Percents are the stored proportions (columns `surv_*`) rounded to whole percents, except two year at 48 months (0.9957), shown as 99.6% so it does not round up to 100%.

| Number in report | Source file | Column or location |
|---|---|---|
| 7,043 customers; 1,869 churned | `km_summary.csv`, row "All customers" | `n`, `events` |
| Group sizes (3,875; 1,473; 1,695; 2,421; 3,096; 1,526) | `km_summary.csv` | `n` |
| Survival at 12, 24, 48, 60 months | `km_summary.csv` | `surv_12m`, `surv_24m`, `surv_48m`, `surv_60m` |
| Customers at risk at those months | `km_summary.csv` | `at_risk_12m`, `at_risk_24m`, `at_risk_48m`, `at_risk_60m` |
| Median 35 months (month-to-month), 65 months (fiber optic), "not reached" | `km_summary.csv` | `median_tenure_months` |
| Contract chi-square 2,353; p < 0.001 (displayed as "< 0.001"; stored `p_value_text` is "< 1e-300", `p_value` is 0.0) | `logrank_tests.csv`, row Contract | `test_statistic`, `p_value_text` |
| Internet chi-square 520; p = 1.14e-113 | `logrank_tests.csv`, row InternetService | `test_statistic`, `p_value_text` |
| No two-year churn before month 25 | `km_curves.csv`, rows Contract / Two year | first row with `events` > 0 is `timeline` = 25 |
| 1.0 to 1.0 interval (two year, 12 and 24 months) | `km_summary.csv`, row Two year | `surv_12m_ci_lower`, `surv_12m_ci_upper`, `surv_24m_ci_lower`, `surv_24m_ci_upper` |
| Median 95% CIs: 32-38 (month-to-month), 60-67 (fiber optic) | `km_summary.csv` | `median_ci_lower`, `median_ci_upper` |
| Longest tenure 72 months | `km_summary.csv` | `max_tenure` |
| No snapshot date in file | `DATA_NOTES.md`, Dates | note text |
| Thin tail; changing gap over time | `RESULTS_NOTES.md`, Limitations and Is the log-rank assumption reasonable | note text |
| Both snapshot limitations | `ISSUE.md`, Agreed definitions; `DATA_NOTES.md` issues 7 and 8 | note text |
| Rounding choice (90% for no internet at 60 months = 0.9048) | `figures/QA_LOG.md`, fig2 note | `km_summary.csv` `surv_60m` |
