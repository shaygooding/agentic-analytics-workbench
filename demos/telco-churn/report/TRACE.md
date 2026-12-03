# Number trace for report.qmd
Files are in `data/processed/results/` unless noted. All survival percents are the stored proportions (`surv_*` columns) x 100, shown to one decimal in every cell (for example 0.9957 = 99.6%, 0.7031 = 70.3%), rounded half up. One year at 48 months is stored as 0.9165 in `km_summary.csv` (0.916547 in `km_curves.csv`, timeline 48) and shown as 91.7%; an earlier draft showed 91.6% in error. Two year at 12 and 24 months is exactly 1.0, shown as 100.0%. Customers at risk are not in the report; they are in the charts.

| Number in report | Source file | Column or location |
|---|---|---|
| 7,043 customers; 1,869 churned | `km_summary.csv`, row "All customers" | `n`, `events` |
| Customers column: 3,875; 1,473; 1,695; 2,421; 3,096; 1,526 (and 7,043 for All) | `km_summary.csv` | `n` |
| Executive summary: 29.7% / 83.2% / 98.6% at 60 months (month-to-month, one year, two year); 51.8% (fiber optic) and 76.1% (DSL) | `km_summary.csv` | `surv_60m` |
| Table 1: all survival cells at 12, 24, 48, 60 months, one decimal; Customers column | `km_summary.csv` | `surv_12m`, `surv_24m`, `surv_48m`, `surv_60m` |
| Median "35 mo" (month-to-month) and "65 mo" (fiber optic) in the table and takeaways; "Not reached" for all others | `km_summary.csv` | `median_tenure_months` |
| Median CIs in brackets: (32–38) month-to-month, (60–67) fiber optic | `km_summary.csv` | `median_ci_lower`, `median_ci_upper` |
| Longest tenure 72 months ("not reached" definition) | `km_summary.csv` | `max_tenure` |
| Contract log-rank statistic 2,353 (takeaway); note shows "p < 0.001" | `logrank_tests.csv`, row Contract | `test_statistic`; `p_value_text` is "< 1e-300" and `p_value` is 0.0, displayed as "< 0.001" |
| Internet service log-rank statistic 520 (takeaway); note shows "p < 0.001" | `logrank_tests.csv`, row InternetService | `test_statistic`; stored `p_value_text` is "1.14e-113", displayed as "< 0.001" (a coarser, still true bound) |
| "Contract is the stronger sign" (Findings, fiber optic takeaway; title) | `logrank_tests.csv` | `test_statistic` 2,353 vs 520 (same n, same 2 df) |
| Past 60 months few customers remain | `RESULTS_NOTES.md`, Limitations, item 3 | note text |
| Gap changes over time; not one fixed effect size | `RESULTS_NOTES.md`, "Is the log-rank assumption reasonable?" | note text |
| No snapshot date in the file | `DATA_NOTES.md`, Dates | note text |
| Left truncation and current-contract limitations | `ISSUE.md`, Agreed definitions; `DATA_NOTES.md` issues 7 and 8 | note text |
| Cox model as next step | `RESULTS_NOTES.md`, Next steps | note text |
| Figure sources | `figures/QA_LOG.md` | fig1, fig2 PASS entries |
