"""
01_check_purchase_gaps.py
=========================
Step 3b of the Revenue Intelligence project: confirm the churn window.

Question: when customers DO come back, how many days do they usually wait?
If we call someone "churned" after 90 days, but many loyal customers normally
wait 120 days between orders, we'd wrongly label them as lost.

DECISION RULE (written before running this script):
    Churn window = the SMALLEST of 90, 120, or 180 days that covers at least
    80% of the gaps between consecutive orders.
    If even 180 days covers less than 80%, we stop and rethink the definition.

Fairness fix (right-censoring, meaning long gaps get cut off by the end of the data):
    A gap that starts in November 2011 can't possibly be longer than a few weeks,
    because the data ends Dec 9, 2011. That would make gaps look shorter than they
    really are. So we only count gaps whose starting order has at least 180 days
    of data after it (the longest window we're testing). Every gap counted had a
    fair chance to be long.

Input:  data/raw/online_retail_ii_combined.csv   (made by 00_profile_raw.py)
Output: docs/churn-window-check.md                 (commit this)

Run from the repo root:
    python projects/revenue-intelligence-fabric/analysis/01_check_purchase_gaps.py
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# File locations
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parents[1]
COMBINED_CSV = PROJECT_DIR / "data" / "raw" / "online_retail_ii_combined.csv"
REPORT_MD = PROJECT_DIR / "docs" / "churn-window-check.md"

ORIGINAL_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity",
    "InvoiceDate", "Price", "Customer ID", "Country",
]

# Rules copied from docs/metric-definitions.md, Section 1
SHEET_1_LAST_DAY = pd.Timestamp("2010-12-10")        # keep sheet 1 BEFORE this date
NON_PRODUCT_CODES = {
    "POST", "DOT", "M", "C2", "D", "S", "BANK CHARGES", "ADJUST",
    "AMAZONFEE", "PADS", "CRUK", "B", "TEST001",
}

# Decision rule settings
CANDIDATE_WINDOWS = [90, 120, 180]   # days, tested smallest first
COVERAGE_TARGET = 0.80               # window must cover at least 80% of gaps
MAX_WINDOW = max(CANDIDATE_WINDOWS)  # used for the right-censoring fix

report_lines = []


def add(text=""):
    """Print a line and keep it for the report file."""
    print(text)
    report_lines.append(text)


# ---------------------------------------------------------------------------
# 1. Load the combined data and keep valid sale lines (known customers only)
# ---------------------------------------------------------------------------
def load_valid_sales(path):
    df = pd.read_csv(
        path,
        dtype={"Invoice": str, "StockCode": str},
        parse_dates=["InvoiceDate"],
    )

    # Remove the sheet overlap: sheet 1 up to Dec 9 2010, sheet 2 from Dec 10 2010
    sheet_names = sorted(df["source_sheet"].unique())   # '...2009-2010' sorts first
    in_sheet_1 = df["source_sheet"] == sheet_names[0]
    keep = (in_sheet_1 & (df["InvoiceDate"] < SHEET_1_LAST_DAY)) | (
        ~in_sheet_1 & (df["InvoiceDate"] >= SHEET_1_LAST_DAY)
    )
    df = df[keep]

    # Remove exact duplicate rows
    df = df.drop_duplicates(subset=ORIGINAL_COLUMNS)

    # Valid sale lines only
    code_upper = df["StockCode"].str.strip().str.upper()
    is_real_product = ~code_upper.isin(NON_PRODUCT_CODES) & ~code_upper.str.startswith("GIFT_")
    df = df[
        df["Invoice"].str.fullmatch(r"\d+", na=False)    # digits only = normal sale
        & (df["Quantity"] > 0)
        & (df["Price"] > 0)
        & is_real_product
        & df["Customer ID"].notna()                      # gaps need a known customer
    ]
    return df


# ---------------------------------------------------------------------------
# 2. Build one row per order, then the gap to that customer's next order
# ---------------------------------------------------------------------------
def build_gaps(sales):
    # One row per order: the order's date is its earliest line time
    orders = (
        sales.groupby(["Customer ID", "Invoice"], as_index=False)["InvoiceDate"]
        .min()
        .sort_values(["Customer ID", "InvoiceDate"])
    )

    # Two orders on the same day count as one buying occasion, so collapse to dates
    orders["order_day"] = orders["InvoiceDate"].dt.normalize()
    days = orders[["Customer ID", "order_day"]].drop_duplicates()

    # For each order day, find the same customer's next order day
    days["next_order_day"] = days.groupby("Customer ID")["order_day"].shift(-1)
    days["gap_days"] = (days["next_order_day"] - days["order_day"]).dt.days
    return days


# ---------------------------------------------------------------------------
# 3. Apply the decision rule
# ---------------------------------------------------------------------------
def main():
    if not COMBINED_CSV.exists():
        raise FileNotFoundError(f"Can't find {COMBINED_CSV}. Run 00_profile_raw.py first.")

    sales = load_valid_sales(COMBINED_CSV)
    days = build_gaps(sales)
    data_end = sales["InvoiceDate"].max().normalize()

    # Right-censoring fix: only order days with 180+ days of data after them
    fair_start_cutoff = data_end - pd.Timedelta(days=MAX_WINDOW)
    eligible = days[days["order_day"] <= fair_start_cutoff]

    # A gap is "observed" if the customer came back. If they never came back,
    # the gap is longer than 180 days (we know that because the data runs 180+
    # days past this order). We count those as "> 180" so they don't get dropped.
    gaps = eligible["gap_days"]
    total = len(eligible)
    came_back = gaps.notna().sum()

    add("# Churn window check (Step 3b)")
    add()
    add("Decision rule, set before running: churn window = smallest of 90 / 120 / 180 days")
    add("covering at least 80% of gaps between consecutive orders.")
    add()
    add(f"Data ends: {data_end.date()}")
    add(f"Only order days on or before {fair_start_cutoff.date()} are counted "
        f"(each had {MAX_WINDOW}+ days of follow-up).")
    add(f"Order days counted: {total:,}   |   followed by another order: {came_back:,} "
        f"({100 * came_back / total:.1f}%)")
    add()

    # Percentiles of the gaps we actually saw (customers who came back)
    add("## Gap length among customers who came back (days)")
    observed = gaps.dropna()
    add("```")
    for q in [0.25, 0.50, 0.75, 0.80, 0.90]:
        add(f"{int(q * 100):>3}th percentile: {observed.quantile(q):6.0f} days")
    add("```")
    add()

    # Coverage: share of ALL eligible order days followed by a return within N days.
    # Customers who never came back count against coverage (they're the 'not covered').
    # We also show coverage among returners only, which is the share the rule uses.
    add("## Coverage by candidate window")
    add("```")
    add(f"{'window':>8} | {'% of returns within window':>27} | {'% of all order days':>20}")
    chosen = None
    for window in CANDIDATE_WINDOWS:
        within = (observed <= window).sum()
        share_of_returns = within / len(observed)
        share_of_all = within / total
        add(f"{window:>5} d  | {100 * share_of_returns:>26.1f}% | {100 * share_of_all:>19.1f}%")
        if chosen is None and share_of_returns >= COVERAGE_TARGET:
            chosen = window
    add("```")
    add()

    add("## Decision")
    if chosen is None:
        add(f"No candidate window covers {int(COVERAGE_TARGET * 100)}% of returns. "
            "Stop and rethink the churn definition before going further.")
    elif chosen == 90:
        add("90 days covers at least 80% of returns. The 90-day window is CONFIRMED.")
    else:
        add(f"90 days is too short. The churn window becomes {chosen} days.")
        add("Update docs/metric-definitions.md (Section 6 and the change log) before any analysis.")

    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"\nSaved report: {REPORT_MD}")


if __name__ == "__main__":
    main()
