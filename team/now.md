# What We're Focused On

Handoff, updated 2026-11-09. This file is the team handoff (CLAUDE.md §3).

**Updated:** 2026-11-09
**Focus:** Weekend 2 on the revenue-intelligence-fabric project (branch feature/revenue-intelligence-fabric). Issue 002 is decided: Power BI gets one Fabric notebook proof run first (Option D), then a .pbip model in the repo as the main model (Option A).
**Active projects:** projects/revenue-intelligence-fabric (public retail dataset, UCI, CC BY 4.0).
**Today:** PRs #2 and #3 merged to main; local main and the branch are at 7aa3837. Since then: 1878cd6 and 546e46e pushed; 2668500 being pushed by Shay; 3762b31, a6ff18d and "Issue 002: decide Option D" (see git log) may not be pushed yet. Shay pushes. Agents stop before every push.

**Next (in Shay's order):**
1. analysis/00 redaction fix: redact staff first names in the example descriptions written to docs/data-profile-raw.md. Must land before anyone reruns rebuild step 1.
2. Step 3: gold tables (fact_sales, fact_cancellations, dim_date) in DuckDB, count-checked.
3. Step 4 (per issue 002: export gold tables to Parquet; confirm with Shay).
4. Fabric notebook run (Option D): upload Parquet, load with a PySpark notebook stored in the repo. Workspace "revenue-intelligence", Lakehouse "online_retail_lakehouse" (empty). Dated screenshots; scribe logs the evidence. Trial ends ~2027-01-07.
5. Option A: .pbip model in the repo (main model), built without time pressure.

**Open:** retro candidates in team/decisions/inbox/scribe-next-retro-candidates.md; issue 002 open questions (PBIP name and clone path, "fabric" folder naming); issue 001 follow-ups (long lines, analysis/04 temp table to CTEs, rai full read of description tables before the README goes public).
