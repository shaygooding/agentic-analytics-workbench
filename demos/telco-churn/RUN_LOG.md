# Run log: telco-churn KM demo

GitHub issue: #6 (https://github.com/shaygooding/agentic-analytics-workbench/issues/6). Local copy: `ISSUE.md`.

| Step | Time (CST, 2026-12-02) | Notes |
|---|---|---|
| Start | 18:33:03 | Request received; issue drafted (`ISSUE.md`); questions sent in one message |
| Shay replied | 18:50 | Approved, with edits to ISSUE.md |
| Issue opened | 18:57:47 | #6, body = ISSUE.md |
| data-intake started | 18:57:56 | Profiling with data-profiler |
| data-intake done | 19:00:16 | 7,043 rows, 1,869 events; DATA_NOTES.md, scripts/01_clean.py |
| statistician started | 19:01:35 | lifelines 0.30.3 in demos/telco-churn/.venv |
| statistician done | 19:04:45 | km_summary, km_curves, logrank tables; RESULTS_NOTES.md |
| viz started | 19:04:45 | |
| viz done | 19:07:22 | fig1, fig2 QA pass; fig3 skipped (redundant) |
| writer started | 19:07:22 | report.md (Quarto not installed) |
| writer done | 19:08:26 | report/report.md (646 words) + TRACE.md; one pre-review fix round |
| reviewer + rai started | 19:08:26 | full review; rai light |
| Review fixes | 19:08–19:13 (not timed separately) | rai 🔴 (customer IDs in data dictionary) fixed by data-intake; writer + viz fix batch; rai re-check all 🟢 |
| End | 19:13:23 | Reviewer: Ready to share; rai: all 🟢. Not committed; awaiting Shay |

## Totals
- Total time: 40 min 20 s (18:33:03 → 19:13:23)
- Waiting on Shay: 16 min 57 s (questions sent shortly after 18:33 → reply at 18:50; send time not logged exactly, so counted from start, which slightly understates agent-only time)
- Agent-only time (total − waiting): 23 min 23 s

## Usage
- Before the run: not recorded, so the run's own usage can't be isolated.
- After the run: _pending: Shay's replies twice had a placeholder ("[your number]%") instead of a figure; add it here._

## Follow-up (after the timed run, not counted above)
- Second commit: replace report.md with report.qmd and render `report.docx` (page 1 fit checked in Word; see REVIEW.md follow-up), fig1 p-value matched to the report, data-profiler skill fix, team decision + wisdom.
