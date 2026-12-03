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
- In the README's method notes, list the exact files used.

## Reader setting

Every report has one reader setting. Use **technical** unless the issue says
**client**.

- **technical** (default): a data science graduate-level audience. Precise,
  professional, concise. Use standard technical terms without glosses.
- **client** (only when the issue says so): plain, professional business
  writing for owners and managers. No bracketed glosses.

In both settings:
- Define a term only if the reader wouldn't know it, in a normal sentence,
  once.
- Lead with the result and its key numbers. Give test statistics after the
  comparison, e.g. "(log-rank χ² = 2,353, p < 0.001)", or in the table note.
- Rank factors by effect size, never by comparing test statistics.
- No questions, asides or study-note phrasing in deliverables.

## Report defaults (apply to every report)

- **Page:** US Letter, 1-inch margins. Body 11 pt minimum; tables, captions
  and table notes may be 10 pt, never smaller. If it does not fit, cut
  words, not facts. Never shrink text or margins below these.
- **Rounding:** round once, from full-precision values, at the last step.
  Never round a value that has already been rounded. (In telco-churn,
  0.916547 was stored as 0.9165, then rounded again for display; the tie
  91.65 came out as 91.6% instead of 91.7%.)
- **Title:** short, left-aligned, and states the finding, not the topic
  ("Churn" alone is a topic).
- **Structure (default order):**
  1. **Executive summary** — 3 to 5 sentences. Put the key numbers in the
     first 3 sentences, then the recommended actions.
  2. **Approach** — data, definitions and method, written for the reader
     setting.
  3. **Findings** — one subsection per finding. Open with a bold one-line
     takeaway, then the numbers (denominator, group, date window), then the
     chart.
  4. **Limitations** — 3 bullets at most: what could make this wrong and what
     the data can't tell us.
  5. **What's next** — next steps and open questions.
- **Keep out of the report:** method details, file lists, software output,
  licence status, and trace files. These go in the README. A one-line data
  credit (source name and link) stays in the report.
- **Byline:** an author byline is allowed.
- **Tables:**
  - Numbered caption ("Table N") above the table.
  - Group size (n) in its own column.
  - Label rows for groups; bold the total row.
  - Numbers right-aligned, text left-aligned.
  - Same decimal places within each kind of number (e.g. every % to one
    decimal; counts and whole-month medians as whole numbers).
  - Confidence intervals (CIs) in round brackets with an en dash, next to
    the estimate, e.g. "35 mo (32–38)" or "12.3% (10.9–13.8)".
  - A short note under the table: denominator, date window, and how missing
    data was treated.
- **P-values:** below 0.001 show as "p < 0.001".
- **Charts:** same font as the report body, saved at the size they are shown,
  numbered "Figure N" in the caption, with alt text (a one-sentence
  description for screen readers). Only `viz` makes final charts.

## Format

- Source: Quarto markdown (`report/report.qmd`), which renders to Word
  (`format: docx`), PDF, HTML, or PowerPoint (`format: pptx`).
  <!-- EDIT ME: default output format for clients -->
- Word reports use the reference document in this skill folder,
  `.claude/skills/report-standards/reference.docx`. Set the path relative to
  the `.qmd` file. From a project's `report/` folder:

  ```yaml
  format:
    docx:
      reference-doc: ../../../.claude/skills/report-standards/reference.docx
  ```

- Render with: `quarto render report/report.qmd --to docx`
- After the final Word render passes its checks, export `report.pdf` from
  `report.docx` with the shared Word helper and commit both, so the report
  reads on GitHub. From the repo root:
  `powershell -NoProfile -ExecutionPolicy Bypass -File shared/word_helper.ps1 -DocxPath <project>/report/report.docx -PdfPath <project>/report/report.pdf`
  The helper prints the page count and closes the Word it started. If it
  cannot confirm that Word closed, it says so and exits with code 2.
- Worked example: `demos/telco-churn/report/report.qmd`.

## Final-file checks (after rendering)

Open the actual output file, not just the source:
- [ ] Letter, 1-inch margins, body text 11 pt or larger (tables, captions,
      table notes 10 pt or larger)
- [ ] Every displayed number rounded once, from full precision
- [ ] Reader setting stated in the issue (default technical) and followed
- [ ] Factors ranked by effect size; test statistics follow the comparison
      or sit in the table note
- [ ] Headings follow the structure above; title states the finding
- [ ] Every figure appears, is numbered "Figure N", is readable at the size
      shown, and has a caption
- [ ] Every table is numbered, follows the table rules, and fits the page
- [ ] No awkward page or slide breaks
- [ ] Numbers match `RESULTS.md`
- [ ] `report.pdf` exported from the final `report.docx` with
      `shared/word_helper.ps1`, and both committed
- [ ] Caveats from the analysts are present; Limitations has 3 bullets or fewer
- [ ] No names of people in the data (customers, staff, etc.) anywhere; the
      author byline is fine

## Windows tip

If Quarto fails with long-path or cache errors on Windows, move the project
to a shorter path (e.g. `C:\repos\...`) before trying anything riskier.
