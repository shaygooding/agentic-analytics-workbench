---
name: visualization-standards
description: House style for every chart in this repo - library choice, chart types, colors, titles, axes, and saving. Use whenever designing, creating, or restyling a chart, plot, figure, or table for a report, slides, or notebook, in any library.
---

# Visualization Standards

Charts follow the report's reader setting. Use **technical** unless the
issue says **client**.

- **technical** (default): a data science graduate-level audience. Precise,
  professional, concise text. Standard technical terms and labels without
  glosses (e.g. "Number at risk", "95% CI").
- **client** (only when the issue says so): plain, professional business
  wording for owners and managers. No bracketed glosses.

In both settings:
- Define a term only if the reader wouldn't know it, in a normal sentence,
  once, in the caption or the report text rather than on the chart.
- Lead with the result: the title states the finding and its key number.
  Test statistics go after the comparison in the subtitle or caption, e.g.
  "Log-rank χ² = 2,353, p < 0.001".
- Rank or order factors by effect size, never by comparing test statistics.
- No questions, asides or study-note phrasing in titles, labels or notes.

The goal is clear communication of one insight per chart.

## Library  <!-- EDIT ME if Shay prefers another default -->
- Default: **matplotlib** (with seaborn where it saves effort).
- **plotnine** (Python's version of R's ggplot2, the style Ryan uses) is welcome
  for grammar-of-graphics charts.
- Use another library only for a clear reason (e.g. interactivity), and note
  why.

## Principles
- Simple over complete. One clear takeaway per chart.
- Remove clutter: extra gridlines, borders, 3D, decoration.
- Interpretable without anyone explaining it.

## Chart types
- **Horizontal bars** for comparing categories (labels stay readable).
- **Lines** for trends over time.
- **Survival curves** (step lines with bands) for time-to-event.
- Avoid pie charts unless there are 2–3 slices.
- Use a table only when exact values matter more than the pattern.
- Sort bars by value unless the categories have a natural order.

## Color  <!-- EDIT ME: replace with Shay's palette -->
- Muted by default; one highlight color for what matters, gray for the rest.
- Highlight: `#2E86AB` · Secondary: `#E07A5F` · Muted gray: `#B0B0B0` ·
  Text: `#333333`
- Never rely on red vs. green alone.

## Titles and labels
- Title = the insight. Good: "Repeat buyers drop off sharply after day 30."
  Weak: "Retention by cohort."
- Subtitle = date range, group, and data source.
- Short, human axis labels with units. Numbers above 10,000 as "10K".
- Bars start at zero. Consistent scales across related charts.
- Avoid unnecessary decimals.

## Saving
- Always save with `save_and_show` from `shared/viz_utils.py` (PNG, 200 dpi,
  to the project's `figures/` folder, with a descriptive lowercase file name
  like `repeat_rate_by_channel`).
- Then run `chart-vision-qa`.
