---
name: issue-scoping
description: Turn a short request into a reviewed GitHub issue that scopes the work and assigns each part to a named agent, BEFORE any analysis starts. Use this whenever the user says "make me an issue", "scope this", "write up the work", "plan this analysis", or describes a new analysis, model, report, skill, or multi-step task for the team, even if they never say the word "issue". Also use it when the user says "work on issue #N" or "work on #N", to load and dispatch an existing issue. Do not start the work itself while scoping; stop after the draft and wait for approval.
---

# Issue scoping

The lead agent owns this skill. Its job is to turn a few sentences of intent
from the user into a written plan (a GitHub issue) that every agent reads
before working. The plan says what "done" means and who does which part, so no
agent works from half the context.

There are two modes:

- **Mode A: Draft an issue.** The user describes new work. You write the plan
  and stop for review.
- **Mode B: Work on an issue.** The user says "work on issue #N". You load the
  approved plan and hand out the workstreams.

---

## Step 0 (both modes): Check what the team actually has

The team changes over time, so never assume. Before drafting or dispatching:

1. List `.claude/agents/`. Only assign work to agents that exist there.
2. List `.claude/skills/`. Only name skills that exist there as required
   standards. If a task would benefit from a skill that does not exist yet
   (for example a survival-analysis skill), say so under "Assumptions to
   confirm" instead of pretending it exists.
3. Read `CLAUDE.md` for the team's working order and rules. If anything in
   this skill conflicts with `CLAUDE.md`, follow `CLAUDE.md` and tell the user
   about the conflict.

---

## Mode A: Draft an issue

### Step 1. Gather context before writing

Read these first. Do not ask the user for anything these sources already
answer.

1. **Data notes.** Look for the data notes `data-intake` writes with the
   `data-profiler` skill. Check `data-intake.md` and `data-profiler` for the
   file name and location (for example `DATA_NOTES.md`). If the work touches a dataset that already has notes, use its exact
   file names, column names, category values (spelled exactly as stored),
   grain, date coverage, and warnings. Never guess a column name or category
   spelling.
   - If the work uses data with **no notes yet**, the first workstream must be
     `data-intake` running `data-profiler` to create them. Every later
     workstream depends on it.
2. **Team memory**, if a `team/` folder exists: past decisions, retros, and
   known gotchas that apply to this kind of work.
3. **Open issues** (`gh issue list`), to avoid duplicating or colliding with
   other work.

### Step 2. Find the decisions only the user can make

Some choices change the answer and should not be guessed. Examples:

- How an outcome is defined (what counts as an "event", "churn", "conversion",
  or "lapse").
- The time window, the cohort definition, or the population included.
- The output format and audience (Word report, notebook, slide deck,
  dashboard).

If any of these are unclear, ask the user **before** drafting, in one short
message with at most three questions. When the user answers, write the answer
into the issue as an **agreed** definition so no agent changes it later.

If something is minor, make a sensible choice and list it under
"Assumptions to confirm" instead of asking.

### Step 3. Write the issue using the template

Use the template at the bottom of this file. Rules:

- **Goal** restates the user's intent in two or three sentences. Keep their
  words where possible.
- **Only include workstreams the work actually needs.** A quick chart does not
  need `modeler` or `writer`. `lead`, `reviewer`, `git`, and `scribe` are
  always included.
- **Every workstream states three things:** what the agent does, which skill or
  standard it follows, and what it hands to whom.
- **Acceptance criteria are checkable.** Each one should be something the
  reviewer can mark yes or no. Avoid "high quality" or "clear"; say what makes
  it clear (for example "every chart labels its sample size").
- **No causal claims unless the design supports them.** If the data is
  observational (watched, not experimented on), say "descriptive" in the goal
  and in the acceptance criteria.
- Keep all new files for this work inside one project folder: copy
  `projects/_template/` and name it the way `CLAUDE.md` says. Use the
  template's folders: `data/raw/` (read-only source data),
  `data/processed/`, `scripts/`, `notebooks/`, `figures/`, `report/`, plus
  its `README.md` and `COST_LOG.md`.

### Step 4. Show the draft and stop

Show the full draft to the user in the chat. Then stop. Do not create the issue
on GitHub, create folders, or start analysis until the user approves or edits
it.

### Step 5. Create the issue after approval

When the user approves:

```bash
# Save the approved text to a file first, so the body keeps its formatting.
# Then create the issue from that file.
gh issue create \
  --title "<short title in plain words>" \
  --body-file projects/<project-folder>/ISSUE.md
```

Tell the user the issue number. If `gh` is not installed or not logged in,
keep the approved text in `projects/<project-folder>/ISSUE.md`, tell the user
it was saved locally, and treat that file as the issue.

---

## Mode B: Work on issue #N

1. Load the issue: `gh issue view N` (or read the local `ISSUE.md`).
2. Re-read any data notes and skills the issue names, and repeat Step 0.
3. `git` creates a branch for the work: `git switch -c issue-N-<short-slug>`.
4. Dispatch workstreams **in dependency order**. An agent does not start until
   the agent it depends on has handed off. Independent workstreams may run at
   the same time.
5. At each handoff, the finishing agent adds a short note (as an issue
   comment, or appended to `ISSUE.md`) saying what it produced and where it
   saved it.
6. When all workstreams are done, `reviewer` checks every acceptance criterion
   and marks each one pass or fail. Failed criteria go back to the owning agent.
7. When all criteria pass, `lead` asks the user before committing. With
   approval, `git` commits, pushes, and opens a pull request that references
   the issue (`Closes #N`).
8. `scribe` logs the agreed definitions, decisions, and lessons in `team/`,
   and runs the `retro` skill.

Do not change an **agreed** definition in the issue during the work. If an
agent finds a reason to change one, stop and ask the user.

---

## Agent roles for workstreams

These are the ten agents in `.claude/agents/`. Defer to each agent's own file
for details; if an agent's file disagrees with this table, the agent's file
wins. Keep each agent inside its lane: an agent coordinates or reviews other
agents' work, it does not redo it.

| Agent | Default responsibility | Usually hands off to |
|---|---|---|
| `lead` | Coordinates. Tracks dependencies, confirms each handoff, keeps the work inside the project folder, asks the user before committing. Does not duplicate specialist work. | everyone |
| `data-intake` | Validates input files: grain, join keys, coverage, date parsing, category values, missing data. Writes or updates the data notes with `data-profiler`. Produces a validated analysis input and data-quality notes. | `statistician`, `modeler` |
| `statistician` | Defines metrics, denominators, windows, and censoring. Chooses and documents statistical methods and checks their assumptions. Runs descriptive and inferential analysis. For time-to-event questions, follows `kaplan-meier-survival`. | `modeler`, `viz`, `writer` |
| `modeler` | Builds and evaluates predictive models. Follows `ml-evaluation` (a model result without it is not a result). | `viz`, `writer` |
| `viz` | Makes every chart from finished results only, following `visualization-standards`, then runs `chart-vision-qa` on each chart and records the result. Labels sample sizes and denominators. Saves figures to the project's `figures/`. | `writer` |
| `writer` | Assembles the deliverable under `report-standards` from finished results and QA'd figures only. Does not run new analysis. | `rai`, `reviewer` |
| `rai` | Responsible-AI review: fairness across groups, privacy and sensitive fields, small-group risks, and wording that overstates what the data supports. | `reviewer` |
| `reviewer` | Independent check of methods, numbers, and the final deliverable against every acceptance criterion. | `lead` |
| `git` | Branch, commits, push, and a pull request that closes the issue. | `lead` |
| `scribe` | Logs decisions, agreed definitions, and lessons to `team/`, and runs `retro` when the issue closes. | — |

When to include optional agents:

- `modeler`: only if the work predicts or classifies something.
- `rai`: whenever the work involves people, customer groups, sensitive
  attributes, recommendations about who to target, or any model that could
  affect people.
- `viz`: only if there are charts.
- `writer`: only if there is a written deliverable.

---

## Issue template

```markdown
## Goal
<2–3 sentences: what question this answers, for whom, and the deliverable.
Say "descriptive" if the data cannot support causal claims.>

## Project folder and deliverables
- Project folder: <copy `projects/_template/` and name it the way
  `CLAUDE.md` says> (all new files live here)
- Deliverable: <e.g. `report/<name>.docx`>
- Reader setting: technical (default) or client (see `report-standards`)
- Figures: `figures/`
- Cost log: `COST_LOG.md`
- Reproduction: `README.md` with the one command that rebuilds everything
- Read-only inputs: <source files, by exact name>

## Context
- Data notes: <path to `DATA_NOTES.md`, or "none yet — data-intake creates it">
- Skills/standards that apply: <only skills that exist in `.claude/skills/`>
- Related issues: <#N, or "none">

## Agreed definitions
- <e.g. Event = three consecutive days with no recorded usage after first use>
- <e.g. Follow-up starts at first observed use; right-censor at 2022-04-30>

## Analysis requirements
- <Joins, exact columns, groups to compare, methods, sample-size reporting,
  how missing data is interpreted, limitations to state>

## Workstreams and handoffs
1. **lead — coordination.** <...>
2. **data-intake — <task>.** Follows `data-profiler`. Hands <what> to
   statistician / modeler.
3. **statistician — <task>.** Follows <e.g. `kaplan-meier-survival`>. Hands
   <definitions, results> to <whom>.
4. **modeler — <task>.** Follows `ml-evaluation`. Hands <what> to <whom>.
5. **viz — <task>.** Follows `visualization-standards`; runs `chart-vision-qa`
   on every figure. Hands QA'd figures to writer.
6. **writer — <task>.** Follows `report-standards`; uses only saved results
   and QA'd figures. Hands the
   deliverable to rai / reviewer.
7. **rai — responsible-use check.** <what to check for this work>
8. **reviewer — acceptance check.** Marks each criterion below pass/fail.
9. **git — branch and PR.** Opens a pull request with `Closes #<N>`.
10. **scribe — log.** Records agreed definitions and lessons in `team/`; runs
    `retro`.

## Acceptance criteria
- [ ] All new files are inside the project folder; inputs are unchanged.
- [ ] The documented command rebuilds the deliverable from the inputs.
- [ ] <Each analysis requirement as a checkable item>
- [ ] Every chart labels its sample size or denominator and has a recorded
      `chart-vision-qa` result.
- [ ] The deliverable states definitions, methods, sample sizes, and
      limitations, and makes no causal claims the data cannot support.
- [ ] rai findings (if rai is included) are resolved or stated as limitations.
- [ ] reviewer has marked every criterion; lead confirms all handoffs.

## Assumptions to confirm
- <Minor choices made while drafting, and any missing skills that would help>
```
