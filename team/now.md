# What We're Focused On

Handoff, updated 2026-12-02. This file is the team handoff (CLAUDE.md §3).

**Updated:** 2026-12-02
**Latest (2026-12-02):** Issue 003 gold tables built and reconciled exactly; committed as 4b1b0fa on branch issue-003-gold-tables (not pushed; Shay pushes). Shay decided the open questions: Q2, report both multi-timestamp invoice counts, labelled (83 across all silver; 82 in fact_sales); Q7, keep DECIMAL scale 3.

**Next step: Issue 003 follow-up (rai 🟡 wording notes, 2026-12-02):**
1. docs/metric-definitions.md:93: say Net Revenue excludes the 1,190 non-product C lines (£746,371.78, Decision 1); label headline figures "net revenue (product lines only)" (also docs/gold-reconciliation.md:89 and the issue Results).
2. -2 label "customer with cancellations only": add "in this data window" (metric-definitions.md:70, :208; gold-reconciliation.md:74; sql/06:3; model-reconciliation.md:14); say 'Unknown' country on -1/-2 means "not recorded".
3. -1 "Unknown customer" (metric-definitions.md:69, :77–78): say "customer ID not recorded (many buyers, not one customer)".
4. metric-definitions.md:94–95: the Orders/AOV rows use bare "Orders"; name total_orders or known_customer_orders (Decision 3).
Also record Shay's Q2/Q7 answers in docs/gold-reconciliation.md (Open questions 2 and 7) and the issue Results.

**Focus:** Weekend 2 on the revenue-intelligence-fabric project (branch feature/revenue-intelligence-fabric). Issue 002 is decided: Power BI gets one Fabric notebook proof run first (Option D), then a .pbip model in the repo as the main model (Option A).
**Active projects:** projects/revenue-intelligence-fabric (public retail dataset, UCI, CC BY 4.0).
**Today:** PRs #2 and #3 merged to main; local main and the branch are at 7aa3837. Since then: 1878cd6 and 546e46e pushed; 2668500 being pushed by Shay; 3762b31, a6ff18d and "Issue 002: decide Option D" (see git log) may not be pushed yet. Shay pushes. Agents stop before every push.

**Next (in Shay's order):**
1. analysis/00 redaction fix: redact staff first names in the example descriptions written to docs/data-profile-raw.md. Must land before anyone reruns rebuild step 1.
2. ~~Step 3: gold tables (fact_sales, fact_cancellations, dim_date) in DuckDB, count-checked.~~ Done 2026-12-02 (Issue 003, 4b1b0fa).
3. Step 4 (per issue 002: export gold tables to Parquet; confirm with Shay).
4. Fabric notebook run (Option D): upload Parquet, load with a PySpark notebook stored in the repo. Workspace "revenue-intelligence", Lakehouse "online_retail_lakehouse" (empty). Dated screenshots; scribe logs the evidence. Trial ends ~2027-01-07.
5. Option A: .pbip model in the repo (main model), built without time pressure.

**Open:** retro candidates in team/decisions/inbox/scribe-next-retro-candidates.md; issue 002 open questions (PBIP name and clone path, "fabric" folder naming); issue 001 follow-ups (long lines, analysis/04 temp table to CTEs, rai full read of description tables before the README goes public).
