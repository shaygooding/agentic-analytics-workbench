---
name: kaplan-meier-survival
description: Survival / time-to-event analysis with Python lifelines - Kaplan-Meier curves, median time-to-event, log-rank tests, and a pointer to Cox models - with correct handling of right-censored data. Use for ANY retention, churn, repeat-purchase, time-to-second-order, subscription-cancellation, or "how long until X happens" question, and before plotting or describing retention over time.
---

# Kaplan-Meier Survival Analysis

Adapted from Ryan Bouchard's kaplan-meier-survival skill, with e-commerce
examples. Reference: https://lifelines.readthedocs.io

## Why this method

Customers who joined recently haven't had as much time to do (or not do)
something. If a customer joined 15 days ago and hasn't bought again, we don't
know whether they'll buy on day 16 or never. That is **right-censoring** (the
event might still happen after we stopped watching). Simple averages treat
these customers wrong. Kaplan-Meier (KM) uses everyone correctly: each person
counts while they're observed, and censored people simply stop counting after
their last observed day.

**Describing KM in a report** (follow the report's reader setting in
`report-standards`; default technical):
> *technical:* Kaplan-Meier estimates of survival to [event], with
> right-censoring at last observation; 95% CIs from Greenwood's formula.
> Descriptive; no adjustment for other factors.
>
> *client:* The curve shows the share of customers who have not yet [had the
> event] at each point in time, including customers observed for only a short
> time. It describes what happened, not why.

## Step 1: Define everything before fitting (write it in PLAN.md)

| Item | Question | E-commerce example |
|---|---|---|
| **Event** | What exactly counts? | Second order placed (or: no order for 90 days = churn) |
| **Time origin** | When does each person's clock start? | Date of first order |
| **Unit** | Days, weeks, months? | Days |
| **End of observation** | When does the data stop? | Last date in the export |
| **Censoring rule** | Who hasn't had the event yet? | No second order by end of data → censored |

Churn events defined as "no purchase for X days" need extra care: a customer
can only be called churned once X days have passed, so the last X days of data
can't produce churn events. State this.

## Step 2: Build the data (one row per customer)

```python
import pandas as pd

# Number each customer's orders in date order (1 = first, 2 = second, ...)
orders = orders.sort_values(["customer_id", "order_date"]).copy()
orders["order_number"] = orders.groupby("customer_id").cumcount() + 1

# One row per customer: first order date, first channel, second order date
first = (orders[orders["order_number"] == 1]
         .set_index("customer_id")[["order_date", "channel"]]
         .rename(columns={"order_date": "first_order",
                          "channel": "first_channel"}))
second = (orders[orders["order_number"] == 2]
          .set_index("customer_id")["order_date"]
          .rename("second_order"))
cust = first.join(second)   # customers with no second order get NaT (missing)

end_of_data = orders["order_date"].max()

# Event happened if a second order exists
cust["event_observed"] = cust["second_order"].notna().astype(int)

# Duration = days until the event, or until end of data if censored
cust["observed_end"] = cust["second_order"].fillna(end_of_data)
cust["duration_days"] = (cust["observed_end"] - cust["first_order"]).dt.days
```

Check: no negative durations; duration-0 events (two orders the same day) are
handled deliberately and noted.

## Step 3: Fit and inspect

```python
from lifelines import KaplanMeierFitter

kmf = KaplanMeierFitter()
kmf.fit(cust["duration_days"], event_observed=cust["event_observed"],
        label="all customers")

kmf.survival_function_       # share who have NOT yet had the event, by day
kmf.confidence_interval_     # 95% band
kmf.median_survival_time_    # day when the curve crosses 50% (may be inf)
kmf.event_table              # at-risk, events, and censored counts per day
```

**Always look at `event_table`** before interpreting. A curve that looks flat
at the end may just mean few people are still being observed.

For repeat purchase, readers often understand the flipped version better:
**cumulative repeat rate = 1 − survival** ("by day 60, 23% had ordered again").

## Step 4: Compare groups

```python
from lifelines.statistics import multivariate_logrank_test

for name, grp in cust.groupby("first_channel"):
    KaplanMeierFitter().fit(grp["duration_days"], grp["event_observed"],
                            label=name)

result = multivariate_logrank_test(cust["duration_days"],
                                   cust["first_channel"],
                                   cust["event_observed"])
result.p_value
```

- The **log-rank test** asks whether the curves differ more than chance would
  explain. It's a test of difference, not of cause.
- Only compare groups with the same event definition and a similar follow-up
  window. If one group joined much later, compare at a common horizon (e.g.
  day 30 or day 60) and say so.
- To see which factors matter *together* (channel, first-order value,
  discount used), use a **Cox proportional hazards model**
  (`lifelines.CoxPHFitter`) and check its key assumption with
  `check_assumptions()`. That's `statistician` work, and it's still
  association, not cause.

## Step 5: Plot (viz)

```python
ax = kmf.plot_survival_function(ci_show=True, show_censors=True,
                                 at_risk_counts=True)
```

Show the confidence band, censor marks or number-at-risk, a takeaway title,
and the follow-up window in the subtitle. Then run `chart-vision-qa`.

## Assumptions and limits (state them)

- Event definition and time origin are clear and applied the same way to
  everyone.
- Censoring is unrelated to the chance of the event (e.g. we didn't stop
  tracking people *because* they were about to buy).
- KM ignores other factors; it's descriptive unless paired with a model.
- Estimates far out in time rest on few people; bands widen.
- A median of `inf` means "median not reached within the observation window,"
  **not** "no risk."

## Reporting checklist

- [ ] Event, time origin, unit, and follow-up window stated
- [ ] Censoring stated in the report's reader setting (technical by default)
- [ ] Number at risk shown or available
- [ ] Estimates reported with 95% intervals
- [ ] Median reported with context (or "not reached")
- [ ] Unequal follow-up between groups acknowledged
- [ ] Wording is descriptive ("customers who first bought via email were more
      likely to buy again"), not causal ("email causes repeat purchases")
- [ ] Factors ranked by effect size (e.g. survival difference at a fixed
      time, or RMST difference), not by comparing log-rank χ²

## Report sentence template

> We measured time from [origin] to [event], in [units]. By day [T], an
> estimated [X%] (95% CI [L%–U%]) of customers had [event]. [Median sentence
> or "The median was not reached within the observation window."] These
> results describe the observed period ([date range]) and are not a forecast
> or a causal explanation.
