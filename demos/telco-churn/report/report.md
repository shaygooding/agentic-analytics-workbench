# How long do telco customers stay?

## The answer
How long customers stay differs a lot by contract type and by internet service. Month-to-month customers leave much sooner than one-year customers, and two-year customers stay longest. Fiber optic customers leave sooner than DSL customers, and customers with no internet service stay longest. These are links (associations) in a snapshot of customers. They do not show that a contract or service causes anyone to stay or leave.

## What we did
We used a data set of 7,043 customers; 1,869 of them churned (left the company). We measured **time** as tenure in months. The **event** is Churn = "Yes". Customers still with the company (Churn = "No") are counted up to their tenure and then stop being followed (this is called censoring). We estimated the share still with the company at each month (Kaplan-Meier survival analysis).

## Evidence
Share still with the company, and how many customers were still being followed ("at risk"), by group. The two charts are under "Figures" on page 2.

| Group (customers) | 12 months | 24 months | 48 months | 60 months | Median tenure |
|---|---|---|---|---|---|
| All (7,043) | 84% (4,974) | 79% (3,927) | 71% (2,303) | 66% (1,483) | not reached |
| Month-to-month (3,875) | 70% (1,967) | 59% (1,202) | 40% (357) | 30% (127) | 35 months (95% CI 32–38) |
| One year (1,473) | 99% (1,371) | 98% (1,172) | 92% (662) | 83% (337) | not reached |
| Two year (1,695) | 100% (1,636) | 100% (1,553) | 99.6% (1,284) | 99% (1,019) | not reached |
| DSL (2,421) | 87% (1,712) | 83% (1,371) | 79% (813) | 76% (530) | not reached |
| Fiber optic (3,096) | 78% (2,216) | 70% (1,760) | 58% (1,037) | 52% (665) | 65 months (95% CI 60–67) |
| No internet (1,526) | 94% (1,046) | 93% (796) | 92% (453) | 90% (288) | not reached |

"Not reached" means fewer than half of the group had left by month 72, the longest tenure in the data. For two-year customers, no one left before month 25, so the 100% at 12 and 24 months has no real confidence interval (a range showing uncertainty). The software prints 1.0 to 1.0, which we do not treat as a real range. Percents are whole numbers, except 99.6% (two year, 48 months), which is shown with one decimal so it is not rounded up to 100% when some customers had left. 100% appears only where survival is exactly 1.0.

**Could the differences be chance?** A log-rank test (a test of whether survival curves differ) finds the gaps unlikely to be chance:
- Contract: chi-square 2,353, p < 0.001.
- Internet service: chi-square 520, p = 1.14e-113.

This does not rule out the snapshot problems below, and grouping by current contract may create part of the contract gap.

## Caveats
- **Missing early leavers (left truncation).** Churn = "Yes" only covers customers who left in the last month, so people who left earlier are missing. This likely overstates how long customers stay. We do not know how big the bias is, and it may be large. Treat the survival levels as upper bounds and rely mainly on how the groups rank. The file has no snapshot date and cannot confirm this claim; it comes from the issue description.
- **Current contract only.** Contract is the contract today, not the one at signup. Someone who moved to a longer contract later is counted in that group for their whole tenure. Two-year groups may partly be defined by having already stayed.
- **Thin tail.** Past 60 months few customers remain, so late estimates are shaky. Treat 60 months as the last reliable checkpoint.
- **The gap changes over time.** Month-to-month customers churn most in the early months, so the log-rank result is not one fixed effect size.
- **One factor at a time.** Contract and internet service overlap, so neither difference stands alone.
- **Use.** This is descriptive. Do not use it to decide who gets offers or service.
- **Sample data.** This is an IBM sample (fictional) dataset, not a real company's customers.

*Data: IBM Sample Datasets, via Kaggle (kaggle.com/datasets/blastchar/telco-customer-churn). Licence: not verified.*

## Figures

![Share of customers still with the company, by contract type](../figures/fig1_km_by_contract.png)

![Share of customers still with the company, by internet service](../figures/fig2_km_by_internet.png)

Number trace: see `TRACE.md` in this folder.
