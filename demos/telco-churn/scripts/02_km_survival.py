"""
02_km_survival.py
-----------------
Kaplan-Meier (KM) survival analysis for the telco churn demo (GitHub issue #6).
Follows the `kaplan-meier-survival` skill.

Reads:  data/processed/telco_clean.csv   (made by scripts/01_clean.py)
Writes: data/processed/results/
    km_summary.csv          one row per group (plus "All customers"): n, events,
                            censored, median tenure with 95% CI, and survival
                            with 95% CI and number at risk at 12/24/48/60 months
    km_curves.csv           full KM curve per group, long format, for viz
    logrank_tests.csv       one multivariate log-rank test per factor
    logrank_pairwise.csv    pairwise log-rank tests, Holm-corrected p-values
    logrank_sensitivity.csv same factor tests with early-weighted (Wilcoxon)
                            weights, a check for non-proportional hazards
    curve_crossing_check.csv  do any two curves in a factor cross?
    churn_rate_by_period.csv  churn per 100 customer-months by tenure period,
                            a rough proportional-hazards check
    effect_sizes.csv        per factor, highest- minus lowest-surviving group:
                            KM survival difference (percentage points, 95% CI
                            from Greenwood SEs) at 12/24/48/60 months, and the
                            RMST difference to 72 months (issue #9). Full
                            precision, not rounded. Rank factors by these,
                            never by the log-rank chi-square.

Definitions (fixed by ISSUE.md, "Agreed definitions"):
    Time   = tenure, in whole months (0 to 72)
    Event  = Churn == "Yes"  (churn_event = 1)
    Censor = Churn == "No"   (current customer, right-censored at tenure)
    Groups = every Contract value and every InternetService value, as stored

All 7,043 rows are kept, including the 11 with tenure 0 (none churned, so they
sit in the risk set at time 0 and do not change the curve).

Nothing here is random, so no seed is needed.

Run from any folder:
    demos/telco-churn/.venv/Scripts/python.exe demos/telco-churn/scripts/02_km_survival.py
"""

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter
from lifelines.statistics import multivariate_logrank_test, logrank_test
from lifelines.utils import median_survival_times, restricted_mean_survival_time
from scipy.stats import norm

# ---------------------------------------------------------------------------
# Paths and settings
# ---------------------------------------------------------------------------

# Build paths from this file's location so the script runs from any folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
IN_FILE = PROJECT_DIR / "data" / "processed" / "telco_clean.csv"
RESULTS_DIR = PROJECT_DIR / "data" / "processed" / "results"

# Months at which we report survival and number at risk (from ISSUE.md)
CHECKPOINT_MONTHS = [12, 24, 48, 60]

# Grouping factors, with groups in a fixed display order (exact stored spellings)
FACTORS = {
    "Contract": ["Month-to-month", "One year", "Two year"],
    "InternetService": ["DSL", "Fiber optic", "No"],
}

# Tenure periods for the rough proportional-hazards check (months, inclusive)
PERIODS = [(1, 1), (2, 12), (13, 24), (25, 48), (49, 72)]

# Flag any estimate that rests on fewer customers than this at the checkpoint
SMALL_AT_RISK = 50

# Restriction time for the restricted mean survival time (RMST), in months.
# 72 is the longest tenure in the file, and every group is observed to 72
# (km_summary.csv, max_tenure), so the RMST is defined for every group.
RMST_HORIZON = 72

# Two-sided 95% normal quantile for the survival-difference CIs (about 1.96)
Z_95 = float(norm.ppf(0.975))

# Expected input size (DATA_NOTES.md). A different count stops the script.
EXPECTED_ROWS = 7043
EXPECTED_EVENTS = 1869


def survival_at(kmf: KaplanMeierFitter, month: int) -> tuple[float, float, float]:
    """Return survival and its 95% CI at a month, reading the KM step function.

    Why a step lookup: KM is flat between event times, so the value at month t
    is the last estimate at or before t. Interpolating would be wrong.
    """
    curve = kmf.survival_function_.iloc[:, 0]
    ci = kmf.confidence_interval_
    position = curve.index[curve.index <= month].max()
    return (
        float(curve.loc[position]),
        float(ci.iloc[:, 0].loc[position]),
        float(ci.iloc[:, 1].loc[position]),
    )


def at_risk_at(durations: pd.Series, month: int) -> int:
    """Customers still observed at the start of a month: tenure >= month.

    This matches lifelines' event_table "at_risk" column.
    """
    return int((durations >= month).sum())


def format_month(value: float) -> str:
    """Show a median or CI bound as a month number, or "not reached" if infinite."""
    if np.isinf(value):
        return "not reached"
    return f"{value:g}"


def fit_group(frame: pd.DataFrame, factor: str, group: str):
    """Fit KM for one group. Return the fitted model, a summary row, and the curve."""

    # Fit the KM curve. lifelines uses the Greenwood variance with a
    # log(-log) transform for the 95% CI, so bounds stay between 0 and 1.
    kmf = KaplanMeierFitter(alpha=0.05)
    kmf.fit(frame["tenure"], event_observed=frame["churn_event"], label=group)

    # Median tenure and its 95% CI. "inf" means the curve never fell to 50%
    # within the 72 months observed, reported as "not reached".
    median_ci = median_survival_times(kmf.confidence_interval_)
    median_value = kmf.median_survival_time_
    row = {
        "factor": factor,
        "group": group,
        "n": len(frame),
        "events": int(frame["churn_event"].sum()),
        "censored": int((frame["churn_event"] == 0).sum()),
        "max_tenure": int(frame["tenure"].max()),
        "median_tenure_months": format_month(median_value),
        "median_ci_lower": format_month(median_ci.iloc[0, 0]),
        "median_ci_upper": format_month(median_ci.iloc[0, 1]),
    }

    # Survival, 95% CI, and number at risk at each checkpoint month
    for month in CHECKPOINT_MONTHS:
        surv, lower, upper = survival_at(kmf, month)
        at_risk = at_risk_at(frame["tenure"], month)
        row[f"surv_{month}m"] = round(surv, 4)
        row[f"surv_{month}m_ci_lower"] = round(lower, 4)
        row[f"surv_{month}m_ci_upper"] = round(upper, 4)
        row[f"at_risk_{month}m"] = at_risk
        row[f"small_at_risk_{month}m"] = at_risk < SMALL_AT_RISK

    # Full curve in long format, joined to the event table so viz has the
    # at-risk, event, and censored counts at every time without refitting
    curve = pd.concat(
        [kmf.survival_function_, kmf.confidence_interval_], axis=1
    )
    curve.columns = ["survival", "ci_lower", "ci_upper"]
    events_table = kmf.event_table[["at_risk", "observed", "censored"]]
    curve = curve.join(events_table, how="left")
    curve = curve.rename(columns={"observed": "events"})
    curve.index.name = "timeline"
    curve = curve.reset_index()
    curve.insert(0, "group", group)
    curve.insert(0, "factor", factor)

    return kmf, row, curve


def p_value_text(p_value: float) -> str:
    """Readable p-value. Values below the smallest double (about 1e-308)
    are stored as 0.0 by the software, so show them as "< 1e-300"."""
    if p_value < 1e-300:
        return "< 1e-300"
    return f"{p_value:.3g}"


def churn_rate_by_period(data: pd.DataFrame, factor: str, groups: list) -> list[dict]:
    """Churn events per 100 customer-months, by tenure period and group.

    Why: a rough check of the proportional-hazards idea behind the log-rank
    test. If the ratio between two groups' rates changes a lot across periods,
    hazards are not proportional, even when the curves do not cross.
    A customer with tenure t is counted as observed in months 1..t, so a
    period [lo, hi] gets min(t, hi) - (lo - 1) months from them (0 if negative).
    """
    rows = []
    for group in groups:
        subset = data[data[factor] == group]
        for low, high in PERIODS:
            in_period = subset["tenure"].between(low, high)
            events = int((in_period & (subset["churn_event"] == 1)).sum())
            months = (subset["tenure"].clip(upper=high) - (low - 1)).clip(lower=0)
            customer_months = int(months.sum())
            rows.append({
                "factor": factor,
                "group": group,
                "period_months": f"{low}-{high}",
                "events": events,
                "customer_months": customer_months,
                "churn_per_100_customer_months": round(100 * events / customer_months, 3),
            })
    return rows


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm step-down correction for multiple tests.

    Why Holm: it controls the chance of any false positive across the set and
    is never less powerful than Bonferroni. Written out to avoid an extra package.
    """
    count = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.empty(count)
    running_max = 0.0
    for rank, index in enumerate(order):
        value = min(1.0, (count - rank) * p_values[index])
        running_max = max(running_max, value)
        adjusted[index] = running_max
    return adjusted.tolist()


def crossing_summary(kmfs: dict, factor: str) -> list[dict]:
    """For each pair of groups, check whether the KM curves cross.

    Why: the log-rank test is most powerful when one group's hazard is a
    steady multiple of another's (proportional hazards). Crossing curves are
    the clearest sign that this does not hold.
    We compare the two curves at every month 0..72 and count sign changes in
    the difference, ignoring gaps under 0.005 (curves touching at the start).
    """
    rows = []
    months = np.arange(0, 73)
    for group_a, group_b in combinations(kmfs.keys(), 2):
        surv_a = kmfs[group_a].survival_function_at_times(months).to_numpy()
        surv_b = kmfs[group_b].survival_function_at_times(months).to_numpy()
        difference = surv_a - surv_b
        signs = np.sign(difference[np.abs(difference) >= 0.005])
        sign_changes = int((np.diff(signs) != 0).sum()) if len(signs) > 1 else 0
        rows.append({
            "factor": factor,
            "group_a": group_a,
            "group_b": group_b,
            "min_diff_a_minus_b": round(float(difference.min()), 4),
            "max_diff_a_minus_b": round(float(difference.max()), 4),
            "sign_changes": sign_changes,
            "curves_cross": sign_changes > 0,
        })
    return rows


def greenwood_sum_at(kmf: KaplanMeierFitter, month: int) -> float:
    """Greenwood sum up to a month: sum over event times t_j <= t of
    d_j / (n_j (n_j - d_j)). This is the estimated variance of log S(t).

    Why written out: lifelines stores only the log(-log) CI, not the SE. This
    is the same sum lifelines uses for that CI (checked in Step 6c).
    A month where everyone at risk churns (n_j = d_j) would make the variance
    infinite; that does not happen at or before 60 months here, so we stop.
    """
    table = kmf.event_table.loc[:month]
    at_risk = table["at_risk"].astype(float)
    events = table["observed"].astype(float)
    if ((at_risk == events) & (events > 0)).any():
        raise SystemExit(f"Greenwood variance undefined at or before month {month}")
    terms = events / (at_risk * (at_risk - events))
    return float(terms.sum())


def greenwood_se_at(kmf: KaplanMeierFitter, month: int) -> float:
    """Greenwood standard error of KM survival at a month, on the linear scale:
    SE[S(t)] = S(t) * sqrt(Greenwood sum)."""
    surv, _, _ = survival_at(kmf, month)
    return surv * np.sqrt(greenwood_sum_at(kmf, month))


def effect_size_rows(kmfs: dict, factor: str, frame: pd.DataFrame) -> list[dict]:
    """Effect sizes for one factor: highest- minus lowest-surviving group.

    Why effect sizes: the log-rank chi-square measures how sure we are that a
    difference exists. It grows with sample size and event count, so it cannot
    rank factors by how large their differences are. A difference in survival
    probability (percentage points) and in RMST (months) can.

    Survival rows: at each checkpoint, the groups with the highest and lowest
    KM survival. CI = difference +/- 1.96 * sqrt(SE_high^2 + SE_low^2), Greenwood
    SEs, groups treated as independent (they are disjoint sets of customers).

    RMST row: area under each KM curve from 0 to 72 months, between the groups
    with the highest and lowest RMST. No CI: lifelines' return_variance gives
    the variance of the restricted lifetime min(T, 72) itself, not the
    sampling variance of the RMST estimate, so it cannot make a CI.
    """
    rows = []
    group_sizes = frame[factor].value_counts()

    # Survival difference at each checkpoint, in percentage points
    for month in CHECKPOINT_MONTHS:
        survival = {group: survival_at(kmf, month)[0] for group, kmf in kmfs.items()}
        group_high = max(survival, key=survival.get)
        group_low = min(survival, key=survival.get)
        se_high = greenwood_se_at(kmfs[group_high], month)
        se_low = greenwood_se_at(kmfs[group_low], month)
        difference = 100 * (survival[group_high] - survival[group_low])
        se_difference = 100 * np.sqrt(se_high**2 + se_low**2)
        at_risk_high = at_risk_at(frame.loc[frame[factor] == group_high, "tenure"], month)
        at_risk_low = at_risk_at(frame.loc[frame[factor] == group_low, "tenure"], month)
        rows.append({
            "factor": factor,
            "measure": "KM survival difference",
            "month": month,
            "units": "percentage points",
            "group_high": group_high,
            "group_low": group_low,
            "n_high": int(group_sizes[group_high]),
            "n_low": int(group_sizes[group_low]),
            "at_risk_high": at_risk_high,
            "at_risk_low": at_risk_low,
            "value_high": 100 * survival[group_high],
            "value_low": 100 * survival[group_low],
            "se_high": 100 * se_high,
            "se_low": 100 * se_low,
            "difference": difference,
            "se_difference": se_difference,
            "ci_lower": difference - Z_95 * se_difference,
            "ci_upper": difference + Z_95 * se_difference,
            "ci_method": "Wald 95% CI, Greenwood SEs, independent groups",
        })

    # RMST to 72 months per group, and the difference between the extremes
    rmst = {
        group: float(restricted_mean_survival_time(kmf, t=RMST_HORIZON))
        for group, kmf in kmfs.items()
    }
    group_high = max(rmst, key=rmst.get)
    group_low = min(rmst, key=rmst.get)
    rows.append({
        "factor": factor,
        "measure": "RMST difference",
        "month": RMST_HORIZON,
        "units": "months",
        "group_high": group_high,
        "group_low": group_low,
        "n_high": int(group_sizes[group_high]),
        "n_low": int(group_sizes[group_low]),
        "at_risk_high": at_risk_at(frame.loc[frame[factor] == group_high, "tenure"], RMST_HORIZON),
        "at_risk_low": at_risk_at(frame.loc[frame[factor] == group_low, "tenure"], RMST_HORIZON),
        "value_high": rmst[group_high],
        "value_low": rmst[group_low],
        "se_high": np.nan,
        "se_low": np.nan,
        "difference": rmst[group_high] - rmst[group_low],
        "se_difference": np.nan,
        "ci_lower": np.nan,
        "ci_upper": np.nan,
        "ci_method": "none: lifelines return_variance is Var[min(T, 72)], "
                     "not the estimator's sampling variance",
    })
    return rows


def main() -> None:
    """Run every step in order and print the counts behind each table."""

    # Step 1: Read the cleaned file and check it is the file we profiled.
    # Why: a changed input should fail loudly, not quietly change results.
    data = pd.read_csv(IN_FILE)
    if len(data) != EXPECTED_ROWS or int(data["churn_event"].sum()) != EXPECTED_EVENTS:
        raise SystemExit(
            f"Unexpected input: {len(data)} rows, {data['churn_event'].sum()} events"
        )
    for factor, groups in FACTORS.items():
        if set(data[factor].unique()) != set(groups):
            raise SystemExit(f"Unexpected groups in {factor}: {data[factor].unique()}")
    print(f"Step 1 - read {len(data):,} rows, {data['churn_event'].sum():,} events")

    # Step 2: Fit KM for all customers, then for every group of each factor.
    summary_rows = []
    curve_frames = []
    fitted = {}
    _, row, curve = fit_group(data, "All customers", "All customers")
    summary_rows.append(row)
    curve_frames.append(curve)
    for factor, groups in FACTORS.items():
        fitted[factor] = {}
        for group in groups:
            subset = data[data[factor] == group]
            kmf, row, curve = fit_group(subset, factor, group)
            fitted[factor][group] = kmf
            summary_rows.append(row)
            curve_frames.append(curve)
    summary = pd.DataFrame(summary_rows)
    curves = pd.concat(curve_frames, ignore_index=True)
    print(f"Step 2 - fitted {len(summary)} KM curves")

    # Step 3: Cross-check a key number with a simple count. Nobody churned at
    # tenure 0, so KM survival at month 1 for all customers must equal
    # 1 - (churners with tenure 1) / (customers with tenure >= 1).
    # Also check that each factor's groups add up to all 7,043 customers.
    at_risk_month1 = int((data["tenure"] >= 1).sum())
    events_month1 = int(((data["tenure"] == 1) & (data["churn_event"] == 1)).sum())
    events_month0 = int(((data["tenure"] == 0) & (data["churn_event"] == 1)).sum())
    hand_surv_month1 = 1 - events_month1 / at_risk_month1
    all_curve = curves[curves["factor"] == "All customers"].set_index("timeline")
    km_surv_month1 = float(all_curve.loc[1, "survival"])
    if events_month0 != 0 or abs(hand_surv_month1 - km_surv_month1) > 1e-12:
        raise SystemExit("Cross-check failed: month-1 survival does not match a hand count")
    group_n_check = summary.groupby("factor")["n"].sum()
    if not (group_n_check.drop("All customers") == EXPECTED_ROWS).all():
        raise SystemExit("Cross-check failed: group sizes do not add up to 7,043")
    print(f"Step 3 - cross-check passed: month-1 survival "
          f"1 - {events_month1}/{at_risk_month1} = {hand_surv_month1:.4f}")

    # Step 4: One multivariate log-rank test per factor (the main test).
    # Why multivariate: it tests all groups of a factor at once, so there is
    # one p-value per factor and no multiple-testing issue for the main answer.
    test_rows = []
    sensitivity_rows = []
    for factor in FACTORS:
        result = multivariate_logrank_test(
            data["tenure"], data[factor], data["churn_event"]
        )
        test_rows.append({
            "factor": factor,
            "test": "multivariate log-rank",
            "n_groups": data[factor].nunique(),
            "n": len(data),
            "events": int(data["churn_event"].sum()),
            "test_statistic": round(float(result.test_statistic), 2),
            "degrees_of_freedom": int(result.degrees_of_freedom),
            "p_value": float(result.p_value),
            "p_value_text": p_value_text(float(result.p_value)),
        })

        # Sensitivity: Wilcoxon weights put more weight on early months, where
        # most customers are still observed. If both tests agree, the answer
        # does not depend on the proportional-hazards shape.
        weighted = multivariate_logrank_test(
            data["tenure"], data[factor], data["churn_event"], weightings="wilcoxon"
        )
        sensitivity_rows.append({
            "factor": factor,
            "test": "multivariate log-rank, Wilcoxon weights",
            "n_groups": data[factor].nunique(),
            "test_statistic": round(float(weighted.test_statistic), 2),
            "degrees_of_freedom": int(weighted.degrees_of_freedom),
            "p_value": float(weighted.p_value),
            "p_value_text": p_value_text(float(weighted.p_value)),
        })
    logrank = pd.DataFrame(test_rows)
    sensitivity = pd.DataFrame(sensitivity_rows)
    print("Step 4 - multivariate log-rank tests done")

    # Step 5: Pairwise log-rank tests (optional extra), Holm-corrected across
    # all 6 pairs (3 per factor). Why: with 6 tests, some would look
    # "significant" by chance at 0.05 without a correction.
    pair_rows = []
    for factor, groups in FACTORS.items():
        for group_a, group_b in combinations(groups, 2):
            in_a = data[factor] == group_a
            in_b = data[factor] == group_b
            result = logrank_test(
                data.loc[in_a, "tenure"], data.loc[in_b, "tenure"],
                event_observed_A=data.loc[in_a, "churn_event"],
                event_observed_B=data.loc[in_b, "churn_event"],
            )
            pair_rows.append({
                "factor": factor,
                "group_a": group_a,
                "group_b": group_b,
                "n_a": int(in_a.sum()),
                "n_b": int(in_b.sum()),
                "test_statistic": round(float(result.test_statistic), 2),
                "p_value_raw": float(result.p_value),
            })
    pairwise = pd.DataFrame(pair_rows)
    pairwise["p_value_holm"] = holm_adjust(pairwise["p_value_raw"].tolist())
    pairwise["p_value_holm_text"] = pairwise["p_value_holm"].map(p_value_text)
    pairwise["correction"] = "Holm, across all 6 pairs"
    print(f"Step 5 - {len(pairwise)} pairwise tests done (Holm-corrected)")

    # Step 6: Check whether curves cross (proportional-hazards sanity check)
    crossing_rows = []
    for factor in FACTORS:
        crossing_rows.extend(crossing_summary(fitted[factor], factor))
    crossing = pd.DataFrame(crossing_rows)
    print(f"Step 6 - crossing check: {int(crossing['curves_cross'].sum())} "
          f"of {len(crossing)} pairs cross")

    # Step 6b: Churn rate by tenure period, for the proportional-hazards check
    period_rows = []
    for factor, groups in FACTORS.items():
        period_rows.extend(churn_rate_by_period(data, factor, groups))
    period_rates = pd.DataFrame(period_rows)
    print("Step 6b - churn rate by period done")

    # Step 6c: Effect sizes per factor (issue #9). Why: the report ranks
    # Contract against InternetService by how large the differences are, and
    # the log-rank chi-square cannot do that (it measures evidence, not size).
    effect_rows = []
    for factor in FACTORS:
        effect_rows.extend(effect_size_rows(fitted[factor], factor, data))
    effect_sizes = pd.DataFrame(effect_rows)

    # Check 1: our Greenwood sum must rebuild lifelines' own log(-log) 95% CI
    # at every checkpoint where survival is below 1. If it does, our SEs use
    # the same variance as the CIs already in km_summary.csv.
    for factor in FACTORS:
        for group, kmf in fitted[factor].items():
            for month in CHECKPOINT_MONTHS:
                surv, lower, upper = survival_at(kmf, month)
                if surv >= 1.0:
                    continue
                log_surv = np.log(surv)
                spread = Z_95 * np.sqrt(greenwood_sum_at(kmf, month)) / log_surv
                rebuilt_lower = np.exp(-np.exp(np.log(-log_surv) - spread))
                rebuilt_upper = np.exp(-np.exp(np.log(-log_surv) + spread))
                if abs(rebuilt_lower - lower) > 1e-9 or abs(rebuilt_upper - upper) > 1e-9:
                    raise SystemExit(f"Greenwood check failed: {factor} {group} {month}m")

    # Check 2: tenure is whole months, so the KM curve is flat within each
    # month and the RMST to 72 is a plain sum: S(0) + S(1) + ... + S(71).
    # This must match lifelines' restricted_mean_survival_time.
    rmst_rows = effect_sizes[effect_sizes["measure"] == "RMST difference"]
    for _, rmst_row in rmst_rows.iterrows():
        for side in ["high", "low"]:
            kmf = fitted[rmst_row["factor"]][rmst_row[f"group_{side}"]]
            hand_rmst = float(kmf.survival_function_at_times(np.arange(0, RMST_HORIZON)).sum())
            if abs(hand_rmst - rmst_row[f"value_{side}"]) > 1e-9:
                raise SystemExit(f"RMST check failed: {rmst_row['factor']} {side}")

    # Check 3: a simple count. No two-year customer churned at tenure 24 or
    # less, so two-year survival at 12 and 24 months must be exactly 100%.
    two_year = data[data["Contract"] == "Two year"]
    early_two_year_churn = int(((two_year["tenure"] <= 24) & (two_year["churn_event"] == 1)).sum())
    contract_rows = effect_sizes[
        (effect_sizes["factor"] == "Contract") & effect_sizes["month"].isin([12, 24])
    ]
    if early_two_year_churn != 0 or not (contract_rows["value_high"] == 100.0).all():
        raise SystemExit("Count check failed: two-year survival at 12/24 months is not 100%")

    # Report whether the same two groups are the extremes at every measure.
    # The curves never cross (Step 6), so we expect one pair per factor.
    pairs = effect_sizes.groupby("factor")[["group_high", "group_low"]].nunique()
    same_pair = bool((pairs == 1).all().all())
    print(f"Step 6c - effect sizes done; Greenwood, RMST and count checks passed; "
          f"same extreme pair at every measure: {same_pair}")

    # Step 7: Save every table. viz and writer read these exact numbers.
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    summary.to_csv(RESULTS_DIR / "km_summary.csv", index=False)
    curves.to_csv(RESULTS_DIR / "km_curves.csv", index=False)
    logrank.to_csv(RESULTS_DIR / "logrank_tests.csv", index=False)
    pairwise.to_csv(RESULTS_DIR / "logrank_pairwise.csv", index=False)
    sensitivity.to_csv(RESULTS_DIR / "logrank_sensitivity.csv", index=False)
    crossing.to_csv(RESULTS_DIR / "curve_crossing_check.csv", index=False)
    period_rates.to_csv(RESULTS_DIR / "churn_rate_by_period.csv", index=False)
    # Full precision on purpose: rounding happens once, at display time
    effect_sizes.to_csv(RESULTS_DIR / "effect_sizes.csv", index=False)
    print(f"Step 7 - wrote 8 tables to {RESULTS_DIR}")

    # Step 8: Print the main tables so the run log shows the numbers
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 50)
    print("\nkm_summary (selected columns):")
    print(summary[[
        "factor", "group", "n", "events", "censored", "median_tenure_months",
        "median_ci_lower", "median_ci_upper",
        "surv_12m", "surv_24m", "surv_48m", "surv_60m",
        "at_risk_12m", "at_risk_24m", "at_risk_48m", "at_risk_60m",
    ]].to_string(index=False))
    print("\nlogrank_tests:")
    print(logrank.to_string(index=False))
    print("\nlogrank_sensitivity:")
    print(sensitivity.to_string(index=False))
    print("\nlogrank_pairwise:")
    print(pairwise.to_string(index=False))
    print("\ncurve_crossing_check:")
    print(crossing.to_string(index=False))
    print("\nchurn_rate_by_period:")
    print(period_rates.pivot_table(
        index=["factor", "group"], columns="period_months",
        values="churn_per_100_customer_months", sort=False,
    ).to_string())
    print("\neffect_sizes (display only; the CSV keeps full precision):")
    print(effect_sizes[[
        "factor", "measure", "month", "group_high", "group_low",
        "at_risk_high", "at_risk_low", "value_high", "value_low",
        "difference", "ci_lower", "ci_upper",
    ]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
