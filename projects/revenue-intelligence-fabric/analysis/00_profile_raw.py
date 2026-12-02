"""
00_profile_raw.py
=================
Step 2 of the Revenue Intelligence project: profile the RAW Online Retail II data
before cleaning anything, so every cleaning rule later is based on real counts.

What this script does:
  1. Reads both Excel sheets (Year 2009-2010 and Year 2010-2011).
  2. Counts each data quality issue we plan to handle (cancellations, missing
     customer IDs, bad prices, fee codes, duplicates, sheet overlap).
  3. Previews customer behavior (repeat rate, churn-label feasibility) to confirm
     the dataset supports retention, funnel, and churn analysis.
  4. Saves a Markdown report to docs/data-profile-raw.md (safe to commit).
  5. Saves one combined CSV to data/raw/ (gitignored). CSV loads much faster than
     Excel. etl/01_load_bronze.py reads this CSV and loads it into a local DuckDB
     database (data/duckdb/revenue.duckdb) as the bronze_online_retail table.

Run from the repo root:
    python projects/revenue-intelligence-fabric/analysis/00_profile_raw.py

Needs: pandas, openpyxl   (pip install pandas openpyxl)
Reading the Excel file takes a few minutes. That's normal.
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# File locations (built from this script's own location, so it runs anywhere)
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parents[1]          # .../revenue-intelligence-fabric
RAW_XLSX = PROJECT_DIR / "data" / "raw" / "online_retail_II.xlsx"
COMBINED_CSV = PROJECT_DIR / "data" / "raw" / "online_retail_ii_combined.csv"
REPORT_MD = PROJECT_DIR / "docs" / "data-profile-raw.md"

# The 8 columns in the original data (used for duplicate checks)
ORIGINAL_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity",
    "InvoiceDate", "Price", "Customer ID", "Country",
]

# Churn definition we plan to use: no purchase within 90 days of the last order
CHURN_WINDOW_DAYS = 90

# ---------------------------------------------------------------------------
# Small helper: print a line AND save it for the Markdown report
# ---------------------------------------------------------------------------
report_lines = []


def add(text=""):
    """Print text to the screen and keep a copy for the report file."""
    print(text)
    report_lines.append(text)


def add_table(df_or_series):
    """Add a small table to the report inside a code block (keeps columns lined up)."""
    add("```")
    add(df_or_series.to_string())
    add("```")


def pct(part, whole):
    """Percent as a readable string, e.g. '24.9%'."""
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


# ---------------------------------------------------------------------------
# 1. Load both sheets into one table
# ---------------------------------------------------------------------------
def load_raw(path):
    """Read every sheet, tag each row with its sheet name, and stack them."""
    print(f"Reading {path.name} (this can take a few minutes)...")
    # sheet_name=None reads ALL sheets into a dict: {sheet name: DataFrame}
    # Invoice and StockCode mix numbers and letters (e.g. 'C489449', 'POST'),
    # so read them as text to avoid pandas guessing wrong.
    sheets = pd.read_excel(path, sheet_name=None, dtype={"Invoice": str, "StockCode": str})

    frames = []
    for sheet_name, frame in sheets.items():
        frame = frame.copy()
        frame["source_sheet"] = sheet_name
        frames.append(frame)

    df = pd.concat(frames, ignore_index=True)

    # Light tidy-up only (no rows removed here): trim stray spaces in text columns
    for col in ["Invoice", "StockCode", "Description", "Country"]:
        df[col] = df[col].astype("string").str.strip()

    # Customer ID comes in as a decimal (e.g. 13085.0) because of blanks.
    # 'Int64' (capital I) is pandas' whole-number type that allows blanks.
    df["Customer ID"] = df["Customer ID"].astype("Int64")

    return df


# ---------------------------------------------------------------------------
# 2. Profile sections
# ---------------------------------------------------------------------------
def profile_shape(df):
    add("## 1. Size and date range by sheet")
    by_sheet = df.groupby("source_sheet").agg(
        rows=("Invoice", "size"),
        first_date=("InvoiceDate", "min"),
        last_date=("InvoiceDate", "max"),
    )
    add_table(by_sheet)
    add(f"Total rows (both sheets stacked): {len(df):,}")
    add()


def profile_sheet_overlap(df):
    """The two sheets may share dates near Dec 2010. Count rows that appear in both."""
    add("## 2. Overlap between the two sheets")
    sheet_names = list(df["source_sheet"].unique())
    if len(sheet_names) != 2:
        add(f"Expected 2 sheets, found {len(sheet_names)}: {sheet_names}. Skipping overlap check.")
        add()
        return

    first = df[df["source_sheet"] == sheet_names[0]][ORIGINAL_COLUMNS]
    second = df[df["source_sheet"] == sheet_names[1]][ORIGINAL_COLUMNS]

    overlap_start = second["InvoiceDate"].min()
    overlap_end = first["InvoiceDate"].max()
    add(f"Sheet 1 ends: {overlap_end}   |   Sheet 2 starts: {overlap_start}")

    # Inner join on all 8 columns = rows that are identical in both sheets
    shared_rows = second.merge(first.drop_duplicates(), on=ORIGINAL_COLUMNS, how="inner")
    add(f"Rows in sheet 2 that exactly match a row in sheet 1: {len(shared_rows):,}")
    add("If this is > 0, the cleaning step must remove the repeated copies.")
    add()


def profile_duplicates(df):
    add("## 3. Exact duplicate rows (all 8 original columns identical)")
    dup_mask = df.duplicated(subset=ORIGINAL_COLUMNS, keep="first")
    add(f"Duplicate rows (extra copies beyond the first): {dup_mask.sum():,} ({pct(dup_mask.sum(), len(df))})")
    add()


def profile_invoices(df):
    """Normal invoices are 6 digits. A letter prefix means something special."""
    add("## 4. Invoice types (by letter prefix)")
    prefix = df["Invoice"].str.extract(r"^([A-Za-z]*)", expand=False).fillna("")
    prefix = prefix.replace("", "(none = normal sale)")
    counts = prefix.value_counts().rename("rows")
    add_table(counts)
    add("'C' = cancellation. Any other letter needs a look before deciding how to treat it.")
    add()


def profile_missing(df):
    add("## 5. Missing values")
    missing = df[ORIGINAL_COLUMNS].isna().sum().rename("missing_rows")
    add_table(missing)

    no_id = df["Customer ID"].isna()
    line_revenue = df["Quantity"] * df["Price"]
    positive_revenue = line_revenue.clip(lower=0)
    add(f"Rows with no Customer ID: {no_id.sum():,} ({pct(no_id.sum(), len(df))} of rows)")
    add(f"Share of positive revenue with no Customer ID: "
        f"{pct(positive_revenue[no_id].sum(), positive_revenue.sum())}")
    add("These rows can count toward total revenue but NOT toward customer metrics.")
    add()


def profile_quantity_price(df):
    add("## 6. Quantity and price problems")
    add(f"Quantity <= 0: {(df['Quantity'] <= 0).sum():,}")
    is_cancel = df["Invoice"].str.startswith("C", na=False)
    add(f"  ...of those, on 'C' (cancellation) invoices: {((df['Quantity'] <= 0) & is_cancel).sum():,}")
    add(f"  ...NOT on cancellation invoices (unexplained): {((df['Quantity'] <= 0) & ~is_cancel).sum():,}")
    add(f"Price == 0: {(df['Price'] == 0).sum():,}")
    add(f"Price < 0: {(df['Price'] < 0).sum():,}")
    add()


def profile_stock_codes(df):
    """Real products have codes that start with 5 digits (e.g. 85123A).
    Anything else is usually postage, fees, or manual adjustments."""
    add("## 7. Non-product stock codes (fees, postage, adjustments)")
    is_product = df["StockCode"].str.match(r"^\d{5}", na=False)
    non_product = df[~is_product]
    add(f"Rows with non-product codes: {len(non_product):,} ({pct(len(non_product), len(df))})")

    summary = (
        non_product.groupby("StockCode")
        .agg(rows=("Invoice", "size"), example_description=("Description", "first"))
        .sort_values("rows", ascending=False)
        .head(25)
    )
    add_table(summary)
    add()

    add("## 8. Product codes with more than one description")
    descs_per_code = df[is_product].groupby("StockCode")["Description"].nunique()
    multi = (descs_per_code > 1).sum()
    add(f"Product codes: {len(descs_per_code):,}   |   with 2+ descriptions: {multi:,} "
        f"({pct(multi, len(descs_per_code))})")
    add("Plan: use the most common description per code in dim_product.")
    add()


def profile_customers(df):
    """Preview customer behavior on rows that look like real, completed sales.
    This is NOT the final cleaning; it just checks the dataset fits our analysis."""
    add("## 9. Customer behavior preview (rough filter, not final cleaning)")
    rough_clean = df[
        df["Customer ID"].notna()
        & df["Invoice"].str.match(r"^\d+$", na=False)      # normal sales only
        & (df["Quantity"] > 0)
        & (df["Price"] > 0)
        & df["StockCode"].str.match(r"^\d{5}", na=False)    # real products only
    ].drop_duplicates(subset=ORIGINAL_COLUMNS)

    add(f"Rows kept by rough filter: {len(rough_clean):,} ({pct(len(rough_clean), len(df))} of raw)")

    # One row per customer: how many orders, first and last order date
    customers = rough_clean.groupby("Customer ID").agg(
        orders=("Invoice", "nunique"),
        first_order=("InvoiceDate", "min"),
        last_order=("InvoiceDate", "max"),
    )
    n_customers = len(customers)
    repeaters = (customers["orders"] >= 2).sum()
    add(f"Customers: {n_customers:,}")
    add(f"Customers with 2+ orders (repeat rate): {repeaters:,} ({pct(repeaters, n_customers)})")

    # Purchase-depth funnel preview: share of customers reaching each order count
    add("Purchase-depth funnel preview (customers with at least N orders):")
    funnel = pd.Series(
        {f"{n}+ orders": (customers["orders"] >= n).sum() for n in [1, 2, 3, 5]},
        name="customers",
    )
    add_table(funnel)

    # Churn-label feasibility: we can only label customers whose last order is
    # at least 90 days before the data ends (otherwise we can't tell yet).
    data_end = df["InvoiceDate"].max()
    cutoff = data_end - pd.Timedelta(days=CHURN_WINDOW_DAYS)
    labelable = (customers["last_order"] <= cutoff).sum()
    add(f"Data ends: {data_end}")
    add(f"Customers whose last order is {CHURN_WINDOW_DAYS}+ days before data end "
        f"(can be labeled churned): {labelable:,} ({pct(labelable, n_customers)})")
    add(f"Customers still inside the {CHURN_WINDOW_DAYS}-day window (censored, "
        f"meaning we can't tell yet): {n_customers - labelable:,}")
    add()

    add("Top 10 countries by number of customers:")
    top_countries = rough_clean.groupby("Country")["Customer ID"].nunique().sort_values(ascending=False).head(10)
    add_table(top_countries.rename("customers"))
    add()


# ---------------------------------------------------------------------------
# 3. Run everything
# ---------------------------------------------------------------------------
def main():
    if not RAW_XLSX.exists():
        raise FileNotFoundError(f"Can't find {RAW_XLSX}. Did Step 1 download finish?")

    df = load_raw(RAW_XLSX)

    add("# Raw data profile: Online Retail II")
    add()
    add(f"Source file: `{RAW_XLSX.name}`  |  Generated by `analysis/00_profile_raw.py`")
    add("All counts are from the raw data, before any cleaning.")
    add()

    profile_shape(df)
    profile_sheet_overlap(df)
    profile_duplicates(df)
    profile_invoices(df)
    profile_missing(df)
    profile_quantity_price(df)
    profile_stock_codes(df)
    profile_customers(df)

    # Save the report (committed to GitHub) and the combined CSV (gitignored)
    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text("\n".join(report_lines), encoding="utf-8")
    df.to_csv(COMBINED_CSV, index=False)

    print(f"\nSaved report: {REPORT_MD}")
    print(f"Saved combined CSV: {COMBINED_CSV}")


if __name__ == "__main__":
    main()
