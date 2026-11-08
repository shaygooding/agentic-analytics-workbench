# Churn window check (Step 3b)

Decision rule, set before running: churn window = smallest of 90 / 120 / 180 days
covering at least 80% of gaps between consecutive orders.

Data ends: 2011-12-09
Only order days on or before 2011-06-12 are counted (each had 180+ days of follow-up).
Order days counted: 23,413   |   followed by another order: 21,032 (89.8%)

## Gap length among customers who came back (days)
```
 25th percentile:     14 days
 50th percentile:     36 days
 75th percentile:     84 days
 80th percentile:    105 days
 90th percentile:    173 days
```

## Coverage by candidate window
```
  window |  % of returns within window |  % of all order days
   90 d  |                       76.6% |                68.8%
  120 d  |                       83.2% |                74.7%
  180 d  |                       90.7% |                81.4%
```

## Decision
90 days is too short. The churn window becomes 120 days.
Update docs/metric-definitions.md (Section 6 and the change log) before any analysis.