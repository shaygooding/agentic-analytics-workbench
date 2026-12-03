# Data notes: telco churn (IBM sample via Kaggle)

Profiled 2026-12-02 by data-intake with `data-profiler`. Full dictionary: `data_dictionary_WA_Fn-UseC_-Telco-Customer-Churn.md`.

## File: `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv` (read-only)

**Grain:** one row = one customer (one `customerID`). Snapshot, one row per customer, no dates.

**Size:** 7,043 rows, 21 columns. No duplicate customers (`customerID` unique) or duplicate rows. Plain ASCII, CRLF line endings, no BOM, header has no stray spaces.

**Dates:** none. No snapshot date in the file, so "last month" is not checkable from the file (see Open questions).

### Columns used by the KM analysis

| Column | Type | Exact values (count) |
|---|---|---|
| `customerID` | text | 7,043 unique, format `dddd-XXXXX` |
| `tenure` | whole number, months | 0 to 72; 73 distinct values; none missing |
| `Churn` | category | `No` 5,174 (censored), `Yes` 1,869 (event) |
| `Contract` | category | `Month-to-month` 3,875; `One year` 1,473; `Two year` 1,695 |
| `InternetService` | category | `DSL` 2,421; `Fiber optic` 3,096; `No` 1,526 |

Other columns (demographics, add-ons, charges) are not needed for KM. `MultipleLines`, `OnlineSecurity` and similar add-ons use `No internet service` / `No phone service` for customers without that service, which is a separate answer, not a missing value.

## Issues found and handling

| # | Issue | Count | Handling | Changes KM? |
|---|---|---|---|---|
| 1 | `TotalCharges` is text, and 11 rows hold a single space instead of a number. Profiler says "0 missing" because it counts only true blanks. | 11 | Not needed for KM, so left out of `telco_clean.csv`. All 11 have `tenure` 0, `Churn` = `No`, so they are new customers with no billed months yet. | No (see row 3) |
| 2 | Profiler gap: whitespace-only cells are not counted as missing. | n/a | Found by a separate check. Suggest the skill count blank-after-strip as missing (team proposal, not done here). | No |
| 3 | `tenure` = 0 (11 rows). KM time 0. | 11 | Kept, not dropped. No event at tenure 0, so they sit in the risk set at time 0 and never change the curve. | No |
| 4 | Heavy early churn: 613 customers at tenure 1, 380 of them churned (62%). 604 of the 3,875 month-to-month customers have tenure ≤ 1. | 613 | Real pattern, not an error. Keep all tenure values. Report early drop in the write-up. | Shape, not an error |
| 5 | Tenure is whole months, so many customers share a time (ties). | all | Standard KM handles ties. Say times are months. | No |
| 6 | Max tenure 72 has 362 customers, almost all `No` (censored). Long-tenure curve is based on few customers. | 362 | Report at-risk counts at 60+ months. | Yes, for late estimates |
| 7 | `Churn` = `Yes` only for customers who left in the last month (per ISSUE.md). Earlier leavers are not in the file. | n/a | Cannot check from the file. Keep the ISSUE.md caveat (left truncation). | Yes: survival is biased toward longer tenure in the early months. State it in the report. |
| 8 | `Contract` is the current contract, not the one at signup. | n/a | Cannot check from the file. Keep ISSUE.md caveat. | Yes: groups may be defined after the outcome. State it. |

No missing values in the five KM columns. No unexpected category values. No negative or non-integer tenure.

## Cleaning (`scripts/01_clean.py`)

| Step | Rows in | Rows out | Note |
|---|---|---|---|
| Read raw | 7,043 | 7,043 | 21 columns |
| Keep 5 columns | 7,043 | 7,043 | `customerID`, `tenure`, `Churn`, `Contract`, `InternetService` |
| Checks (tenure, categories, unique ID) | 7,043 | 7,043 | Script stops on any failure |
| Add `churn_event` (1 = Yes, 0 = No) | 7,043 | 7,043 | Used as the KM event flag |
| Drop rows | 7,043 | 7,043 | 0 dropped |

Output: `data/processed/telco_clean.csv`, 7,043 rows, 6 columns. Event count 1,869. Censored 5,174.

## Question guide

- **Survival by `Contract` or `InternetService`:** use `telco_clean.csv`. Both groups have no missing values and every customer is in one group.
- **Overall churn rate:** 1,869 of 7,043 (26.5%), but this is a snapshot, so it is not a yearly rate.
- **Anything about charges or payments:** the file cannot support it in the cleaned set (`TotalCharges` left out). Use the raw file if needed; the 11 blanks are not billed yet.
- **Customers who left before the snapshot month:** the file cannot answer this. Left truncation (ISSUE.md).

## Open questions

1. **Tenure 0 (11 rows):** keep them (current default, no effect on the curve) or exclude them as "not yet a customer"? Shay to decide. The result is the same either way; only the at-risk count at time 0 changes.
2. **Left truncation (ISSUE.md):** the claim that `Churn` = `Yes` covers only customers who left last month cannot be confirmed from the file. I have assumed it is true because ISSUE.md says so. Confirm the source wording before the report says it as fact.
3. **Profiler fix:** should `data-profiler` count whitespace-only cells as missing? That would have flagged the 11 blanks as missing rather than as a warning. Proposal for team/decisions/inbox, not written here.
