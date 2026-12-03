"""
03_charts.py
------------
Final charts for the telco churn demo (GitHub issue #6), made by viz.

Reads (saved tables only, nothing is refit):
    data/processed/results/km_curves.csv
    data/processed/results/km_summary.csv
    data/processed/results/logrank_tests.csv
Writes:
    figures/fig1_km_by_contract.png
    figures/fig2_km_by_internet.png

Run from anywhere:  .venv/Scripts/python.exe scripts/03_charts.py
fig3 (12/24/48/60-month comparison) was skipped on purpose: the at-risk row and
checkpoint lines on fig1 and fig2 already show those months, and exact values
belong in the report table.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no screen needed, we only save files
import matplotlib.pyplot as plt
import pandas as pd

# Paths: project root is one level above scripts/
PROJECT = Path(__file__).resolve().parents[1]
RESULTS = PROJECT / "data" / "processed" / "results"
FIGURES = PROJECT / "figures"
FIGURES.mkdir(exist_ok=True)

# Shared helper that saves every chart the same way (PNG, 200 dpi)
sys.path.insert(0, str(PROJECT.parents[1] / "shared"))
from viz_utils import save_and_show  # noqa: E402

# House colors (visualization-standards) plus a darker gray so the third
# group is readable. Colors differ in lightness too, not just hue.
BLUE = "#2E86AB"
ORANGE = "#E07A5F"
GRAY = "#6B6B6B"
TEXT = "#333333"
MONTHS_SHOWN = [0, 12, 24, 36, 48, 60, 72]   # at-risk row and x ticks
CHECKPOINTS = [12, 24, 48, 60]               # lightly marked in the plot
THIN_TAIL_START = 60                         # last reliable checkpoint

# Figures are placed in the Word report at 6.5 x 3.9 inches, so they are made
# at exactly that size and fonts are real print sizes (7pt or larger).
FIG_SIZE = (6.5, 3.9)
plt.rcParams.update({
    "font.family": "Calibri",   # matches the report body text
    "font.size": 8,
    "axes.edgecolor": "#999999",
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
})


def load_tables():
    """Load the three saved result tables."""
    curves = pd.read_csv(RESULTS / "km_curves.csv")
    summary = pd.read_csv(RESULTS / "km_summary.csv")
    logrank = pd.read_csv(RESULTS / "logrank_tests.csv")
    return curves, summary, logrank


def make_km_chart(factor, groups, colors, curves, summary, logrank,
                  title, filename, key_label, tail_label_y):
    """
    Draw one KM chart (curves + 95% bands + at-risk row) and save it.

    groups : list of (stored_value, display_label) in legend order
    colors : one color per group
    """
    fig = plt.figure(figsize=FIG_SIZE)
    # Top panel = curves, thin bottom panel = number at risk. Margins leave
    # room for title and subtitle on top, footer below, and padding on the
    # right so the month-72 labels do not touch the image edge.
    grid = fig.add_gridspec(2, 1, height_ratios=[4.2, 1.3], hspace=0.5,
                            left=0.115, right=0.925, top=0.775, bottom=0.185)
    ax = fig.add_subplot(grid[0])
    ax_risk = fig.add_subplot(grid[1], sharex=ax)

    # Shade the thin tail (few customers observed) and mark checkpoints lightly
    ax.axvspan(THIN_TAIL_START, 72, color="#EDEDED", zorder=0)
    ax.text(66, tail_label_y, "Thin tail:\nfew customers\nobserved",
            ha="center", va="center", fontsize=7.5, color=GRAY)
    for month in CHECKPOINTS:
        ax.axvline(month, color="#D5D5D5", lw=0.6, ls=":", zorder=1)

    for (stored, label), color in zip(groups, colors):
        one = curves[(curves["factor"] == factor) & (curves["group"] == stored)]
        one = one.sort_values("timeline")
        n = int(summary.loc[(summary["factor"] == factor)
                            & (summary["group"] == stored), "n"].iloc[0])
        x = one["timeline"]
        survival = one["survival"] * 100

        # Band only where the interval has real width. Zero-event stretches
        # have a 1.0 to 1.0 interval, which is not a real interval.
        has_width = (one["ci_upper"] - one["ci_lower"]) > 1e-9
        ax.fill_between(x, one["ci_lower"] * 100, one["ci_upper"] * 100,
                        where=has_width, step="post", color=color,
                        alpha=0.18, lw=0, zorder=2)
        ax.step(x, survival, where="post", color=color, lw=1.6, zorder=3,
                label=f"{label}  (n = {n:,})")

        # At-risk counts at the chosen months
        y_row = len(groups) - 1 - groups.index((stored, label))
        for month in MONTHS_SHOWN:
            at_risk = int(one.loc[one["timeline"] == month, "at_risk"].iloc[0])
            ax_risk.text(month, y_row, f"{at_risk:,}", ha="center",
                         va="center", fontsize=7.5, color=color,
                         fontweight="bold")

    # Note for any group with a long zero-event start (1.0 to 1.0 interval).
    # Only a stretch running from month 1 for 12+ months counts as real.
    for (stored, label), color in zip(groups, colors):
        one = curves[(curves["factor"] == factor) & (curves["group"] == stored)]
        one = one.sort_values("timeline")
        no_width = (one["ci_upper"] - one["ci_lower"]) <= 1e-9
        last_flat = 0
        for month, flat in zip(one["timeline"], no_width):
            if not flat:
                break
            last_flat = int(month)
        if last_flat >= 12:
            ax.text(
                14, 80,
                f"{label}: no one left before month {last_flat + 1},\n"
                f"so no confidence band is drawn up to month {last_flat}.",
                fontsize=7.5, color=color, va="center")

    # Axes: y starts at 0 and is in percent
    ax.set_xlim(0, 72)
    ax.set_ylim(0, 101)
    ax.set_ylabel("% of customers still with the company")
    ax.set_yticks(range(0, 101, 20))
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:.0f}%")
    ax.tick_params(labelbottom=False)
    ax.grid(axis="y", color="#EEEEEE", lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    legend = ax.legend(loc="lower left", frameon=False, fontsize=8,
                       title=key_label, title_fontsize=7.5)
    legend._legend_box.align = "left"

    # At-risk row
    ax_risk.set_ylim(-0.6, len(groups) - 0.4)
    ax_risk.set_yticks([])
    ax_risk.set_xticks(MONTHS_SHOWN)
    ax_risk.set_xlabel("Months as a customer (tenure)")
    for side in ("top", "right", "left"):
        ax_risk.spines[side].set_visible(False)
    ax_risk.set_title("Customers still being observed (number at risk)",
                      loc="left", fontsize=7.5, color=GRAY, pad=2)

    # Title = takeaway; subtitle = log-rank result, scope, and data source.
    test = logrank[logrank["factor"] == factor].iloc[0]
    # Display text only: the report shows p-values as "< 0.001". We print that
    # only if the stored p_value really is below 0.001 (a stored 0 means the
    # value was too small to store, so it still counts). If a future rerun
    # gives a larger p-value, fall back to the stored p_value_text so the chart
    # never claims something the table does not support.
    if test["p_value"] < 0.001:
        p_text = "< 0.001"
    else:
        stored_text = str(test["p_value_text"])
        p_text = stored_text if stored_text.startswith("<") else "= " + stored_text
    subtitle = (
        f"Log-rank test, {int(test['n_groups'])} groups: "
        f"chi-square = {test['test_statistic']:,.0f}, p {p_text}. "
        f"Bands are 95% confidence intervals.\n"
        f"All {int(test['n']):,} customers, IBM telco snapshot, "
        f"tenure 0 to 72 months."
    )
    fig.text(0.02, 0.985, title, ha="left", va="top", fontsize=10,
             fontweight="bold", color=TEXT, linespacing=1.15)
    fig.text(0.02, 0.89, subtitle, ha="left", va="top", fontsize=7.5,
             color=GRAY, linespacing=1.2)
    footer = ("Snapshot data: survival levels are likely overstated "
              "(size unknown); compare groups, not levels. Descriptive only.")
    if factor == "Contract":
        footer += "\nContract = current contract, not at signup."
    fig.text(0.02, 0.012, footer, ha="left", va="bottom", fontsize=7.5,
             color=GRAY, linespacing=1.2)

    # Saved directly instead of with save_and_show: that helper crops to the
    # content ("tight"), which would change the 6.5 x 3.9 in shape the report
    # needs. 300 dpi keeps small text sharp in Word.
    out_path = FIGURES / f"{filename}.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {out_path}")
    return out_path


def pct_at_60(summary, factor, stored):
    """Survival at 60 months as a whole percent, straight from km_summary."""
    row = summary[(summary["factor"] == factor) & (summary["group"] == stored)]
    return row["surv_60m"].iloc[0] * 100


def main():
    curves, summary, logrank = load_tables()

    # Figure 1: Contract
    mtm = pct_at_60(summary, "Contract", "Month-to-month")
    one = pct_at_60(summary, "Contract", "One year")
    two = pct_at_60(summary, "Contract", "Two year")
    make_km_chart(
        factor="Contract",
        groups=[("Month-to-month", "Month-to-month"),
                ("One year", "One year"),
                ("Two year", "Two year")],
        colors=[ORANGE, BLUE, GRAY],
        curves=curves, summary=summary, logrank=logrank,
        title=(f"Month-to-month customers leave much sooner:\n"
               f"{mtm:.0f}% remain after 5 years, vs {one:.0f}% (one year) "
               f"and {two:.0f}% (two year)"),
        filename="fig1_km_by_contract",
        key_label="Contract type",
        tail_label_y=44,
    )

    # Figure 2: InternetService ("No" is stored for no internet service)
    fiber = pct_at_60(summary, "InternetService", "Fiber optic")
    dsl = pct_at_60(summary, "InternetService", "DSL")
    none = pct_at_60(summary, "InternetService", "No")
    make_km_chart(
        factor="InternetService",
        groups=[("Fiber optic", "Fiber optic"),
                ("DSL", "DSL"),
                ("No", 'No internet service (stored as "No")')],
        colors=[ORANGE, BLUE, GRAY],
        curves=curves, summary=summary, logrank=logrank,
        title=(f"Fiber optic customers leave sooner than DSL:\n"
               f"{fiber:.0f}% remain after 5 years, vs {dsl:.0f}% (DSL) "
               f"and {none:.0f}% (no internet service)"),
        filename="fig2_km_by_internet",
        key_label="Internet service",
        tail_label_y=25,
    )


if __name__ == "__main__":
    main()
