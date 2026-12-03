# Chart QA log (viz, 2026-12-02)

Method: chart-vision-qa. Each PNG was opened and inspected after saving. Charts are built by `scripts/03_charts.py` from `km_curves.csv`, `km_summary.csv` and `logrank_tests.csv` only (nothing refit).

## fig1_km_by_contract.png: PASS (after 1 fix round)
- Checked: title and subtitle fully visible; no overlaps; legend clear of data; text 9.5pt or larger; y-axis is "% of customers still with the company" from 0; n per group in legend; log-rank shown from `p_value_text` ("p < 1e-300"); at-risk row matches `km_curves.csv`; 95% bands visible; 12/24/48/60 checkpoints dotted; thin tail past 60 months shaded and labelled; blue/orange/gray differ in lightness, so not hue-only.
- Fixed in round 1: the zero-width-interval note named the wrong group and its arrow crossed the curves. It now reads "Two year: no one left before month 25, so no confidence band is drawn up to month 24", placed in open space with no arrow. The thin-tail label overlapped the x-axis, so it was moved inside the shaded area. The legend title was re-aligned.
- Remaining note: the "5 years" in the title is the 60-month value from `km_summary.csv` (30%, 83%, 99%), rounded to whole percents.

## fig2_km_by_internet.png: PASS (after 1 fix round)
- Checked: same checklist as fig1. Log-rank shown as "p = 1.14e-113" from `p_value_text`. The group stored as "No" is labelled `No internet service (stored as "No")`. No group has a 1.0 to 1.0 interval, so no band note is needed.
- Fixed in round 1: thin-tail label moved off the x-axis, legend title aligned.
- Remaining note: the title's 90% for no internet service is 90.5% in RESULTS_NOTES.md (value 0.9048 rounded). Tell writer to cite one rounding consistently.

## fig3: not made
It would repeat the 12/24/48/60-month values already marked on fig1 and fig2 (checkpoint lines and at-risk row). Exact values are better as a report table from `km_summary.csv`.

## Footer wording update (reviewer item 4): PASS, both figures
Footers now read "Snapshot data: survival levels are likely overstated (size unknown); compare groups, not levels. Descriptive only." Fig1 adds "Contract = current contract, not at signup." Re-ran the script and re-inspected both PNGs: footer text fully visible, no overlap with the x-axis label, nothing else changed.

## fig1 p-value display (Shay's request): PASS
Subtitle now shows "p < 0.001" for the Contract log-rank test, to match the report. The stored `p_value_text` is "< 1e-300" and the script overrides it for display only. fig2 unchanged. Re-inspected fig1: subtitle fully visible, nothing else changed.

## Polish pass for the Word report (Shay): PASS, both figures
chart-vision-qa was run on both PNGs (opened and inspected). Changes: saved at exactly 6.5 x 3.9 in (1950 x 1170 px, 300 dpi) to match `width=6.5in height=3.9in` in report.qmd; Calibri for all chart text; smallest text is 7.5pt at print size; title, subtitle, curves, at-risk rows and footer all legible with no overlaps or clipping; right padding added so the month-72 at-risk labels clear the edge; no "Figure N" inside the images; fig2 subtitle now "p < 0.001" (display text only, as fig1). Fixed during QA: fig1 thin-tail label touched the month-to-month curve (moved up). Note: these two charts are saved with `fig.savefig` instead of `save_and_show`, because that helper crops to content and changed the aspect ratio away from 6.5:3.9.

## Technical-voice text pass (issue #9): PASS, both figures
chart-vision-qa was run on both PNGs (opened and inspected). Glosses removed from titles, subtitles, axis labels, legends, at-risk label, annotation, tail label and footers; y-axis "Survival (%)"; row label "Number at risk"; subtitle "Log-rank χ² = …, p < 0.001. Shaded: 95% CI." (p < 0.001 guard kept); fig2 legend label "No internet service". Size (6.5 x 3.9 in, 300 dpi), Calibri, 7.5pt minimum and right padding unchanged. Checked: no clipping or overlaps, χ² and en dash render in Calibri, all numbers still read from the results tables. Report render status is not covered by this entry (see the next entry).

## Review fixes M2, S3 (issue #9): PASS, both figures
chart-vision-qa was run on both PNGs (opened and inspected). Tail label is now "Sparse tail" (an "n at risk < 150" threshold is false at month 60: 337 and 1,019 customers at risk for fig1's one-year and two-year groups, 665 and 530 for fig2's fiber optic and DSL). Footer now "Left-truncated snapshot; survival levels likely overstated. Descriptive only." (fig1 keeps "Contract = current contract."). The subtitle source "(IBM telco sample)" became plain text. No bracketed glosses remain; only data labels such as "(n = 3,875)" and group names in titles. No clipping or overlaps. `report/report.docx` was last rendered before these PNGs were regenerated, so it is stale until the report is re-rendered.
