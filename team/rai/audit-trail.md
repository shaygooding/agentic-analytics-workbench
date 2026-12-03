# RAI Audit Trail

Append-only. One line per finding. **Never paste the sensitive data itself.**

| Date | Project | File | Category | Verdict | Fix status |
|---|---|---|---|---|---|
| 2026-11-09 | revenue-intelligence-fabric | projects/revenue-intelligence-fabric/analysis/05_check_unknown_products.py (also analysis/04 and etl/05 printers) | Personal data in console output (staff first name in free-text description) | 🟡 | Decision (Shay): no masking before this commit; logged as a follow-up in issue 001; console only, never commit console output; carry into the README limitations. |
| 2026-11-09 | revenue-intelligence-fabric | projects/revenue-intelligence-fabric/docs/data-profile-raw.md | Staff first name in an already-committed doc | 🟡 | Decision (Shay): redact to [staff name] in a separate commit after step 8; no history rewrite. |
| 2026-11-09 | revenue-intelligence-fabric | projects/revenue-intelligence-fabric/ (step 8 artifacts) | Secrets / customer IDs in docs / causal language / stray data files / fairness | 🟢 | None found; no action. |
| 2026-12-02 | demos/telco-churn | data_dictionary_WA_Fn-UseC_-Telco-Customer-Churn.md (customerID section, "Examples") | Row-level customer ID values (3) in a committable file, public repo | 🔴 | Fixed 2026-12-02 (data-intake): Examples now "withheld". Re-checked: no ID-shaped values in any committable file, incl. report/TRACE.md and REVIEW.md. Now 🟢. |
| 2026-12-02 | demos/telco-churn | README.md, report/report.md | Dataset licence not stated (credit to IBM via Kaggle present) | 🟡 | Fixed 2026-12-02 (writer): report footer says "Licence: not verified". Now 🟢. |
| 2026-12-02 | demos/telco-churn | report/report.md, Caveats | Missing "descriptive only, not for deciding offers or service" line; sample/fictional status not stated | 🟡 | Fixed 2026-12-02 (writer): both lines added. Now 🟢. |
| 2026-12-02 | demos/telco-churn | scripts, other md, figures, report | Secrets / personal paths / emails / protected-trait targeting | 🟢 | None found; no action. |
