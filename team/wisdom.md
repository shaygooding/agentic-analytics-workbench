# Team Wisdom

Short, reusable lessons learned through real projects. Not transcripts.
Each entry: **Pattern:** what to do. **Context:** when it applies.
`scribe` adds entries after Shay approves them in a retro.

## Patterns

<!-- Example:
**Pattern:** Compare cohorts at a common horizon (e.g. day 60), not "to date."
**Context:** Any retention or repeat-purchase comparison where groups joined
at different times.
-->

**Pattern:** Never let a profiling or dictionary tool print real ID or free-text values into a file that will be shared. Show counts, length ranges, and patterns instead.
**Context:** Any data profile or data dictionary that may land in a repo or report. Found in the telco-churn demo (issue #6), where real customer IDs reached a committable file and rai flagged it 🔴. Fix it in the profiler skill, not per project.

**Pattern:** At the start of every run, the lead checks the current branch and confirms local `main` matches `origin/main` before any work starts.
**Context:** Any new run or session. The telco-churn demo (issue #6) started on the wrong branch (issue-003-gold-tables) with a stale local `main`.

**Pattern:** Check that required tools and packages are installed (for example Quarto, lifelines) before a timed run, not in the middle of it.
**Context:** Any run with a deadline or a report build. In telco-churn (issue #6), Quarto and lifelines were missing and found mid-run.

**Pattern:** Set the writer's one-page limit at about 500 words, and check word count before calling a page done.
**Context:** Any "one-page" report or summary. In telco-churn (issue #6), page 1 came out at 717 words against a one-page target.

**Pattern:** When a value changes, update it everywhere it appears (report, charts, trace, notes) in the same round.
**Context:** Any late edit to a reported number or its display. In telco-churn (issue #6), the Contract p-value changed to "p < 0.001" in the report but the fig1 subtitle still said "p < 1e-300".

**Pattern:** Round once, from full-precision values, at the last step. Never round a value that has already been rounded.
**Context:** Any number shown in a report, table or chart. In telco-churn (issue #6), One year at 48 months showed 91.6% instead of 91.7% because 0.916547 was stored as 0.9165 in a results table, then rounded again for display; the tie 91.65 came out as 91.6% (0.9165 x 100 is 91.6499... in floating point).

**Pattern:** Do not use `lifelines.utils.restricted_mean_survival_time(..., return_variance=True)` for an RMST CI. It returns Var[min(T, τ)] across individuals, not the sampling variance of the RMST estimate. Use an analytic Greenwood-type variance or a seeded bootstrap.
**Context:** Any RMST effect size or CI in survival work (lifelines 0.30.3). Found in the telco-churn demo (issue #9) while building the effect-size table.

**Pattern:** Any script that opens Word through COM automation must quit Word in a `finally` block, so it runs even if a check fails.
**Context:** Any script that builds or checks a .docx through Word COM. In telco-churn (issue #9), an orphaned hidden Word instance kept report.docx locked and blocked the render.

**Pattern:** Run every Word check or PDF export through `shared/word_helper.ps1`. It records the Word process it starts, quits it in `finally`, and stops only that process if it is still running. Never write a one-off Word COM script.
**Context:** Any page count, Word check or `report.pdf` export. Tested in issue #16: after a document is opened, Word often stays running after `Quit()`, so one-off scripts leave hidden Word processes that lock the file.
