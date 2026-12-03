# Claude Analytics Agents

Multi-agent AI system for end-to-end data science and analytics, built with Claude Code subagents. The design was inspired by a multi-agent analytics example by Ryan Bouchard built on [Squad](https://github.com/github/squad). This version uses only Claude Code subagents and Claude models; a Squad version is planned. Analysis and model evaluation standards come from University of Michigan Master of Applied Data Science coursework.
Detailed method-selection and failure-analysis guides based on that coursework
are kept locally and not published, because the course materials aren't
licensed for redistribution.

## Layers
- **Layer 1 (foundation):** `CLAUDE.md`, the agent team in `.claude/agents/`,
  core skills, shared helpers in `shared/`, and team memory in `team/`.
- **Layer 2 (methods):** one skill per technique (`kaplan-meier-survival`,
  `ml-evaluation`, ...).
- **Layer 3 (domain packs):** knowledge about one kind of data or client
  (Shopify, YouTube analytics, ...).

## The team
| Agent | Model | Job |
|---|---|---|
| lead | opus | Scope, plan, routing, delivery checklist |
| data-intake | haiku | Profiling, cleaning, joins, data notes |
| statistician | opus | Descriptive stats, cohorts, A/B tests, survival analysis |
| modeler | opus | Predictive and unsupervised models (follows `ml-evaluation`) |
| viz | sonnet | All final charts + visual QA |
| writer | sonnet | Reports and slides from approved artifacts |
| reviewer | opus | Fact-checking, method audit, devil's advocate |
| rai | sonnet | Privacy, fairness, secrets, misleading content |
| git | haiku | Careful Git help; never acts without permission |
| scribe | haiku | Team memory: decisions, wisdom, learned preferences |

Agents only run when a task needs them. Change any `model:` line to adjust
cost, and check usage after a test run.

## Skills
| Skill | Use |
|---|---|
| issue-scoping | Turns a short request into a scoped GitHub issue before work starts. |
| data-profiler | Profile any dataset into a data dictionary (script included) |
| ml-evaluation | Required standards for any model, plus method-selection guide |
| kaplan-meier-survival | Retention / time-to-event analysis with censoring |
| visualization-standards | House chart style |
| chart-vision-qa | Visual QA checklist for every saved chart |
| report-standards | Report structure and "assemble, don't recompute" contract |
| retro | End-of-project lessons → approved updates |

## Team memory (`team/`)
`decisions.md` (standing rules), `decisions/inbox/` (proposals),
`wisdom.md` (lessons), `now.md` (current focus), `rai/` (privacy policy and
audit trail).

## Setup
1. Python 3.10+ and:
   `pip install pandas openpyxl pyarrow matplotlib seaborn plotnine scikit-learn shap lifelines`
2. Optional for reports: install Quarto (quarto.org).
3. Open the folder in Claude Code (`claude` in a terminal here).
4. Ask: "List the subagents and skills available in this project."
5. Start a project: copy `projects/_template/` to `projects/YYYYMMDD_name/`,
   put data in `data/raw/`, and ask the lead for a plan.
