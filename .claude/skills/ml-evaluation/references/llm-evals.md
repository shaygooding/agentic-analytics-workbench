# Evaluating LLM-Based Models and Pipelines

Based on Hamel Husain, "Your AI Product Needs Evals" (2024). Use this when the
thing being evaluated is an LLM prompt, an LLM classifier, or an AI pipeline,
including this workbench's own agents.

"It seemed to work when I tried it" (a vibe check) is a start, not an
evaluation.

## Level 1: Assertions (cheap, run on every change)

- Write fast, automatic checks (assertions) for things that must always be
  true. Examples: output is valid JSON; label is one of the allowed values; no
  internal IDs leaked; required fields present; numbers in a summary match the
  source table.
- Organize tests by **feature and scenario** (e.g. "no matching records," "one
  match," "many matches").
- Generate test inputs, including synthetic ones made by an LLM, that cover
  every scenario. Make them hard. If the model passes everything, the tests
  are too easy.
- The pass rate doesn't have to be 100%. Decide what failure rate is
  acceptable for this use.
- Re-run on every prompt or code change. Track pass rates over time.

## Level 2: Human review and model-graded review

- **Log every run** (inputs, outputs, intermediate steps) so you can look at
  them.
- **Look at the data.** Read many outputs, especially early on. Make
  reviewing easy (a simple viewer, filters by scenario). Keep reading until
  you stop learning new things.
- **Label good/bad** (binary) with a short written reason. Binary labels are
  easier to keep consistent than 1–10 scores.
- **LLM-as-judge:** an LLM can grade outputs, but only after you check it
  against human labels. Measure **precision and recall** of the judge against
  the human, not raw agreement (agreement misleads when classes are
  imbalanced). Re-check periodically.
- Use the strongest model you can afford for judging.

## Level 3: Real-world testing

For anything used by real people or clients, measure the outcomes that
actually matter (A/B tests where possible). Only for mature work.

## Applying this to the workbench itself

Treat the agent team as a model that needs evals:
- Build a few **test projects with planted answers** (fake data where you
  know the true effect, plus planted problems like leakage, duplicates, and
  mislabeled categories).
- Assertions: did the profiler catch the planted problems? Did the modeler
  use a time/group split when the data called for it? Did the reviewer flag
  the leaky feature?
- Re-run the test projects after changing any charter, skill, or model tier
  (for example, switching the modeler or statistician from Opus to Sonnet). This shows
  whether a cheaper setup is still good enough.
