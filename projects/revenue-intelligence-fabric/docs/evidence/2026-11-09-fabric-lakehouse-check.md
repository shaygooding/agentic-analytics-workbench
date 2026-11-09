# Fabric trial and Lakehouse check, 2026-11-09

**Source:** Screenshot taken by Shay on 2026-11-09 (taskbar clock 2:19 PM, 11/9/2026), shared in session. The image is not stored in the repo.

## Shay's statements

Quoted exactly. Read-only (quoted text is never edited; corrections go in dated notes below it).

- "Trial is active since 2026-11-09 (the 11-08 "blocked" note predates the hotspot workaround)."
- "The job posting names Fabric in the core responsibilities."

## What the screenshot shows

Observations only. Nothing inferred.

- URL host: app.fabric.microsoft.com, a Lakehouse item page (GUIDs omitted here).
- Lakehouse name: shopify_revenue_lakehouse. Workspace in the left rail: "shopify-revenue".
- Top right: "Trials activated: 59 days left".
- Explorer: shopify_revenue_lakehouse, with empty Tables and Files folders.
- Banner: "A SQL analytics endpoint for SQL querying is being created with this item."
- Ribbon: "New semantic model" is greyed out (no tables yet). "Get data" and "New Spark SQL query" are available.
- Landing tiles: Upload files, Start with sample data, New shortcut, New Dataflow Gen2, New copy job.

## What it settles

- The trial works, and a Lakehouse can be created. This answers Open question 1 in `docs/issues/002-power-bi-data-path.md`.
- It supersedes the "Fabric trial blocked; support ticket filed" note in the subject of commit 7dd1424. That commit subject is as cited in issue 002. It was not re-checked against git history when this file was written.

## Open point (flagged, not decided)

The Lakehouse and workspace are named "shopify...". The project's data is the UCI Online Retail II dataset, not Shopify. Under the honesty rule (CLAUDE.md section 8), the name may mislead in screenshots. Shay decides whether to rename it.

## Trial end

59 days from 2026-11-09 is 2027-01-07. This matches Shay's "~2027-01-07".

## Update 2026-11-09 (after rename)

Added 2026-11-09, 2:33 PM (per screenshot clock). The original observations above are unchanged.

**Shay's note, quoted exactly:**

"2026-11-09: workspace renamed to revenue-intelligence; Lakehouse recreated as online_retail_lakehouse (empty); new screenshot taken."

### What the second screenshot shows (observations only)

Screenshot shared in session, taskbar clock 2:33 PM, 11/9/2026. The image is not stored in the repo.

- URL host: app.fabric.microsoft.com, a Lakehouse item page (GUIDs omitted here). The lakehouse ID in the URL differs from the first screenshot's.
- Lakehouse name: online_retail_lakehouse. Workspace in the left rail: "revenue-intelligence".
- Top right: "Trials activated: 59 days left".
- Explorer: online_retail_lakehouse, with empty Tables and Files folders.
- Banner: "A SQL analytics endpoint for SQL querying was created with this item."
- Ribbon: "New semantic model" appears enabled in this screenshot (it was greyed out in the first).
- Landing tiles: the same five as before.

### Effect on the open point

Resolved 2026-11-09, see the update above. The "shopify…" naming flagged in "Open point" is resolved by the rename and recreate, per Shay's note and the second screenshot. The original Open point text is left as written.

### Note on the first Lakehouse

Shay confirmed on 2026-11-09 that the first Lakehouse (shopify_revenue_lakehouse) was deleted. A third screenshot (workspace view, not stored in the repo) shows workspace "revenue-intelligence" containing only two items: online_retail_lakehouse (type Lakehouse) and online_retail_lakehouse (type SQL analytics endpoint); no shopify_revenue_lakehouse is listed; top right "Trials activated: 59 days left".
