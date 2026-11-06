---
name: chart-vision-qa
description: Visual quality check for every saved chart image before it is delivered or put in a report. Use after saving any chart, before embedding a chart in a report or slides, when reviewing another agent's chart, and when checking a rendered Word, PDF, or PowerPoint file. Catches cut-off labels, overlapping text, misleading axes, and unreadable sizes that code review can't see.
---

# Chart Vision QA

Adapted from Ryan Bouchard's chart-vision-qa skill. Code review catches logic
errors but not visual ones: a cut-off title or a legend covering data only
shows up in the rendered image, and it quietly erodes trust in the analysis.

## How to run it

1. **Open the saved image** (e.g. `figures/repeat_rate_by_channel.png`) with
   the Read tool and look at it.
2. If the chart is in a finished report or deck, **also check the rendered
   file** at real reading or slide size, not just the PNG.
3. Go through the checklist. Fix, re-save, and re-check until clean.
4. Record the result in the QA handoff table (see the `viz` agent).

## Checklist

### 1. Rendering and layout — is anything broken?
- [ ] No cut-off axis labels, tick labels, or legend text
- [ ] Title and subtitle fully visible
- [ ] No overlapping text or labels
- [ ] Legend doesn't cover data
- [ ] Not squished or stretched
- [ ] Balanced white space; figure size fits the content

### 2. Readability — can a busy reader get it in a few seconds?
- [ ] Text at least ~10pt in reports, 18–24pt for slides
- [ ] Enough contrast between series and background
- [ ] No more than 5–7 competing colors or categories
- [ ] Dense points aren't hiding the pattern (overplotting)
- [ ] Gridlines light or absent
- [ ] Direct labels used where they'd beat a legend

### 3. Communication and accuracy — does it tell the truth?
- [ ] Title states the takeaway, not just the metric
- [ ] Bar charts start at zero
- [ ] Side-by-side charts share scales, or the difference is called out
- [ ] Units shown (%, $, orders, days)
- [ ] Large numbers formatted (1.2M, 45K)
- [ ] No red-vs-green-only encoding (color-blind safe)
- [ ] Dates unambiguous ("Mar 2026", not "03")
- [ ] Values match the source CSV
- [ ] Uncertainty shown when statistician or modeler provided it

### 4. Presentation context
- [ ] Makes sense on its own, without someone explaining it
- [ ] 16:9 shape for slides (about 10 × 5.5 inches)
- [ ] At least 150 dpi (we save at 200)
- [ ] Colors and fonts consistent with the project's other charts

### 5. Survival curves (when relevant)
- [ ] Confidence bands visible and distinct from the line
- [ ] Censoring marks and/or number-at-risk visible
- [ ] Interpretation questions go to `statistician`, not viz

## Common fixes

| Problem | Fix |
|---|---|
| Cut-off x labels | Switch to horizontal bars, abbreviate, or widen the figure |
| Clipped title | `fig.tight_layout()` or more top margin |
| Overlapping labels | Fewer labels, larger figure, or the `adjustText` package |
| Legend over data | Move it outside the plot or use direct labels |
| Text too small | Raise `base_size` (plotnine) or font sizes (matplotlib) |
| Bars not from zero | `ax.set_ylim(bottom=0)` / `scale_y_continuous(limits=(0, None))` |
| Raw big numbers | Use a thousands/millions formatter |
