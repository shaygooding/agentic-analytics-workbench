---
name: ml-evaluation
description: Required evaluation standards for ANY machine learning or statistical model in this repo, supervised or unsupervised: classification, regression, clustering, topic models, density estimation, and LLM-based classifiers. Use this whenever a plan includes training, tuning, comparing, or choosing a model; whenever reporting model performance; and whenever reviewing someone else's model. Also use it to choose a method (see references/method-selection.md). Results that skip these steps are not ready to share.
---

# ML Evaluation Standards

These rules combine general model-evaluation practice with ideas from two
published sources, listed under **Sources** at the end of this file (Riley,
2019; Husain, 2024). They are the minimum bar, not extras.

A detailed method-selection guide (`references/method-selection.md`) is kept
locally and not published, because the course materials it draws on aren't
licensed for redistribution. If the file is missing, start with the simplest
reasonable method and justify the choice in writing.

Work through the stages in order. Write what you did at each stage in
`RESULTS.md` under an **Evaluation** heading. If a stage doesn't apply, say why
in one line instead of skipping it silently.

---

## Stage 0: Get the objective right (before any code)

A precise model that answers the wrong question is worse than no model.

- **Name the real goal.** What decision does the prediction support? A model
  can solve a narrower or different problem than the one the decision needs.
  In a medical example, the useful output was a yes/no on whether someone
  needs a doctor's visit, and naming the exact illness was not required
  (Riley, 2019).
- **Name the costs of each error.** Is a false alarm (false positive) or a
  miss (false negative) worse? By how much? This decides the metric.
- **Check the metric matches the goal.** A model can score well on the
  training loss (the error it was optimized for) and still fail the real
  task. For instance, a model scored only on how well it predicts the next
  single step can look accurate, yet its output falls apart once those
  predictions are fed back in and run forward over a long stretch
  (Riley, 2019).
- **Check the label.** Are the labels trustworthy? If experts disagree, a
  single label or a majority vote may be wrong. Note it.
- **Pick the method** with `references/method-selection.md`. Start with the
  simplest reasonable method.

## Stage 1: Split the data to match real use

Random splits are only correct if rows are truly independent and the future
looks like the past. Usually they aren't. Choose the split that mirrors how
the model will be used:

| Situation | Split to use |
|---|---|
| Predicting the future (churn next month, next order) | **Time-based split:** train on earlier data, test on later data |
| Same person/store/product appears in many rows | **Group split:** each customer appears in train OR test, never both (`GroupKFold`) |
| Will be used on new kinds of cases (new stores, new categories) | Hold out whole groups that look like the new cases |
| Imbalanced classes | **Stratified split** so each split keeps the class mix |
| Rows truly independent, same population | Random split is fine |

Rules:
- **The test set is touched once**, at the end. Tuning and model choice use a
  validation set or cross-validation (repeated train/validate rounds) on the
  training data only.
- **All preprocessing is fit on training data only** (scaling, imputing
  missing values, encoding, feature selection). Use an sklearn `Pipeline` so
  this happens automatically inside cross-validation.
- When unsure which split is right, try two and report both. A big gap
  between them is itself a finding.

## Stage 2: Hunt for leakage and hidden variables

Leakage means the model sees information it won't have at prediction time.
Hidden variables (confounders) are outside factors that drive both the
features and the target, so the model learns the wrong pattern. In one
physics example, a model that seemed to have learned how plasma experiments
behave was mostly picking up *when* each experiment took place
(Riley, 2019).

Required checks:
- **Availability check:** For each feature, confirm it is known *before* the
  moment of prediction. (Example: "number of support tickets this month"
  leaks if you're predicting this month's churn.)
- **Too-good check:** If performance looks surprisingly high, assume leakage
  until proven otherwise. Look at the top features first.
- **Proxy-model check:** Train a quick model to predict nuisance variables
  (date, batch, data source, store ID) from your features. If it succeeds
  easily, your main model may be using those instead of real signal.
- **Time-only check:** For data collected over time, fit a model using only
  the date/time. If it nearly matches your real model, be suspicious.
- **Duplicate check:** Confirm no near-identical rows sit in both train and
  test.

If a check fails: normalize or remove the leaking feature, change the split,
or soften the conclusions. Write down which.

## Stage 3: Choose and report the right metrics

Always compare against a **baseline**: a dummy model (`DummyClassifier` /
`DummyRegressor`) AND a simple model (e.g. logistic or linear regression). A
model that barely beats the baseline is not a win.

**Classification**
- Always show the **confusion matrix** (table of right and wrong predictions
  by class).
- Report **precision** (when it says yes, how often it's right), **recall**
  (of the real yeses, how many it found), and **F1**. Say which one the goal
  favors (from Stage 0).
- With imbalanced classes, never lead with accuracy. Use PR-AUC (area under
  the precision-recall curve) or per-class metrics.
- If predicted probabilities will be used as probabilities (e.g. "70% chance
  of churn"), check **calibration** (do 70% predictions come true about 70%
  of the time?). Calibrate with `CalibratedClassifierCV` on a separate
  dataset, not the train, validation, or test sets.

**Regression**
- Report RMSE (punishes big misses) or MAE (treats all misses equally; use
  when predicting the median or when outliers shouldn't dominate).
- Plot **residuals** (actual minus predicted) against predicted values.
  They should look like random scatter around zero. A funnel shape means the
  noise changes with the value (heteroscedasticity); a curve means a missing
  non-linear pattern.
- Check sample size: about 30 rows per feature for ordinary least squares;
  fewer than that, see method-selection.md for robust or Bayesian options.

**Unsupervised (clustering, topic models, density)**
- No single right answer, so check **stability**: rerun with different
  random seeds and on subsamples. Clusters that change a lot aren't real.
- Report a quality score (silhouette for clusters; coherence for topics;
  held-out negative log-likelihood for density estimates, lower is better).
- Do a **human sense check**: describe each cluster/topic in plain words. If
  you can't, it may not be useful.
- Best of all, evaluate on the downstream task the output is used for.

**Uncertainty, always**
- Report spread, not just one number: mean ± standard deviation across
  cross-validation folds, or a bootstrap confidence interval.

## Stage 4: Compare approaches fairly

- Try at least two reasonable approaches (plus the baselines).
- Use the **same splits, same folds, same metrics** for every model.
- Don't declare a winner on a tiny difference. Check whether the gap is
  bigger than the fold-to-fold variation; use a paired test across folds if
  it matters.
- Include practical factors: training time, prediction speed,
  interpretability, maintenance effort.

## Stage 5: Robustness checks

- **Ablation test:** remove one feature (or group of features) at a time and
  measure the drop. Shows what the model truly depends on and exposes
  over-reliance on a single feature.
- **Hyperparameter sensitivity:** vary key settings (e.g. tree depth,
  regularization strength) across a range. If small changes swing results a
  lot, the model is unstable; prefer a more stable setting.
- **Learning curve:** plot performance against training-set size. Still
  rising means more data would help; flat means more data won't.
- **Train vs. validation gap:** a large gap suggests overfitting
  (memorizing); both low suggests underfitting (too simple).

## Stage 6: Failure analysis

Metrics say *how much* the model fails; failure analysis says *why*. Look
closely at a handful of wrong predictions that differ from each other, use the
raw rows and a feature-level explanation (such as SHAP) to work out what drove
each one, and turn what you learn into a specific fix. Also check results by
segment (customer type, channel, region), because a good overall score can
hide a group the model fails badly.

A detailed failure-analysis guide (`references/failure-analysis.md`) is kept
locally and not published, because the course materials it draws on aren't
licensed for redistribution.

## Stage 7: Report

In `RESULTS.md` under **Evaluation**, include: the objective and error costs;
the split and why; leakage checks run and results; baseline vs. model metrics
with spread; robustness findings; failure-analysis findings and fixes; known
limits. Every number must trace to a script or notebook cell.

---

## Red flags: stop and investigate before continuing

- Near-perfect scores
- Test set used during tuning or feature selection
- Preprocessing fit on all data before splitting
- One feature carrying most of the importance
- Big gap between random-split and time/group-split results
- Results that change a lot with the random seed
- Model barely beats the dummy baseline
- Accuracy reported on imbalanced data with no precision/recall

## When an LLM is part of the model

If the "model" is an LLM prompt or pipeline (e.g. an LLM classifier), also
follow `references/llm-evals.md`.

## Sources

- Riley, "Three pitfalls to avoid in machine learning," Nature, 2019, PubMed
  31363197. Cited above as (Riley, 2019).
- Hamel Husain, "Your AI Product Needs Evals" (2024). Cited above as
  (Husain, 2024); see `references/llm-evals.md`.
