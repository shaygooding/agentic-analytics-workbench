---
name: report-standards
description: Standards for assembling reports, summaries, and slide decks from finished analysis - structure, the artifact contract (assemble, never recompute), Quarto rendering to Word/PDF/slides, and final-file checks. Use whenever creating, editing, rendering, or checking any report or presentation deliverable.
---

# Report Standards

Adapted from Ryan Bouchard's quarto-reporting-standards skill.

## The artifact contract

The report is a **presentation step, not an analysis step.**
- Use only approved, saved artifacts: tables in `data/processed/results/`,
  QA-passed charts in `figures/`, and statements in `RESULTS.md`.
- Never load raw data, recompute numbers, rerun notebooks, or regenerate
  charts while writing. Problems go back to the owner.
- In the method notes, list the exact files used.

## Structure (default order)

1. **Executive summary** — the decision-relevant answer in 3–5 sentences,
   plus recommended actions.
2. **Approach** — what we did, in plain words.
3. **Assumptions and limits** — what could make this wrong; what the data
   can't tell us.
4. **Findings** — one section per finding: headline sentence, chart, two to
   four sentences of explanation with the denominator, group, and date window.
5. **Appendix** — data sources, definitions, method details, file list.

Keep it short. Detail goes in the appendix, not the main story.

## Format

- Source: Quarto markdown (`report/report.qmd`), which renders to Word
  (`format: docx`), PDF, HTML, or PowerPoint (`format: pptx`).
  <!-- EDIT ME: default output format for clients -->
- Give every figure alt text (a one-sentence description for screen readers).
- Render with: `quarto render report/report.qmd --to docx`

## Final-file checks (after rendering)

Open the actual output file, not just the source:
- [ ] Headings follow the structure above
- [ ] Every figure appears, is readable at real size, and has a caption
- [ ] Tables fit the page; no awkward page or slide breaks
- [ ] Numbers match `RESULTS.md`
- [ ] Caveats from the analysts are present
- [ ] No personal data (names, emails) anywhere

## Windows tip

If Quarto fails with long-path or cache errors on Windows, move the project
to a shorter path (e.g. `C:\repos\...`) before trying anything riskier.
