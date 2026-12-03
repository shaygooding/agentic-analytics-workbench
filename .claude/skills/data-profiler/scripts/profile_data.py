"""
profile_data.py
---------------
Creates a Markdown data dictionary for one tabular data file.

Usage:
    python profile_data.py <data_file> [--out output.md] [--sheet SheetName]

Two built-in rules:
    1. Privacy: example values are never printed for identifier columns or
       free-text columns. The report says "withheld" instead.
    2. Blanks: empty or spaces-only text cells count as missing.

Why this is a script instead of an AI step:
    Profiling is the same every time. Doing it in code is cheaper (no model
    tokens), faster, and gives identical results on every run, which makes
    the work reproducible.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Settings you can tune
# ---------------------------------------------------------------------------

# Columns with this many unique values or fewer are treated as categories,
# and every value is listed with its count.
MAX_CATEGORIES_TO_LIST = 15

# A column is flagged as "heavily missing" above this share of blanks.
HIGH_MISSING_SHARE = 0.20

# Share of text values that must parse as dates/numbers before we flag a
# text column as "probably dates/numbers stored as text".
PARSE_SUCCESS_SHARE = 0.90


# ---------------------------------------------------------------------------
# Step 1: Load the file
# ---------------------------------------------------------------------------

def load_data(path: Path, sheet: str | None) -> pd.DataFrame:
    """Read the file based on its extension."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, low_memory=False)
    if suffix == ".tsv":
        return pd.read_csv(path, sep="\t", low_memory=False)
    if suffix in (".xlsx", ".xls"):
        # sheet_name=0 means "first sheet" when no sheet is given
        return pd.read_excel(path, sheet_name=sheet if sheet else 0)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    sys.exit(f"Unsupported file type: {suffix}")


# ---------------------------------------------------------------------------
# Step 2: Helper checks used on each column
# ---------------------------------------------------------------------------

def blank_text_to_missing(series: pd.Series) -> tuple[pd.Series, int, int]:
    """Treat empty and spaces-only text cells as missing.

    Returns (cleaned series, count of empty cells, count of spaces-only cells).
    Why: a cell holding just " " looks filled in to pandas, so it would slip
    past the missing-value counts. Only text cells change. Numbers, dates, and
    real blanks (NaN) are left alone.
    """
    # Numbers, dates, and true/false columns cannot hold spaces, so skip them
    is_text_column = pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)
    if not is_text_column:
        return series, 0, 0

    # Flag cells that are exactly "" (empty) and cells made only of spaces,
    # tabs, or line breaks (spaces-only, e.g. " ")
    is_empty = series.map(lambda v: isinstance(v, str) and v == "").astype(bool)
    is_spaces_only = series.map(
        lambda v: isinstance(v, str) and v != "" and v.strip() == ""
    ).astype(bool)

    # Replace both kinds with NaN so every later check ignores them
    cleaned = series.mask(is_empty | is_spaces_only)
    return cleaned, int(is_empty.sum()), int(is_spaces_only.sum())


def share_parsing_as_dates(values: pd.Series) -> float:
    """Share of non-blank text values that pandas can read as dates."""
    sample = values.dropna().astype(str).head(500)  # a sample keeps this fast
    if sample.empty:
        return 0.0
    parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
    return parsed.notna().mean()


def share_parsing_as_numbers(values: pd.Series) -> float:
    """Share of non-blank text values that are really numbers (e.g. '12.50')."""
    sample = values.dropna().astype(str).head(500)
    if sample.empty:
        return 0.0
    # Remove common formatting like $ and commas before testing
    cleaned = sample.str.replace(r"[$,]", "", regex=True).str.strip()
    parsed = pd.to_numeric(cleaned, errors="coerce")
    return parsed.notna().mean()


def describe_kind(series: pd.Series) -> str:
    """Give each column a simple kind: number, date, true/false, category, or text."""
    if pd.api.types.is_bool_dtype(series):
        return "true/false"
    if pd.api.types.is_numeric_dtype(series):
        return "number"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"
    if series.nunique(dropna=True) <= MAX_CATEGORIES_TO_LIST:
        return "category"
    return "text"


def is_likely_id(series: pd.Series, kind: str, n_rows: int, n_missing: int, n_unique: int) -> bool:
    """Flag a likely identifier column: every non-blank value is unique.

    No minimum row count. If a column is unsure, hiding its values is the
    safe failure. Whole-number columns count too, since keys are often
    integers, but decimal numbers do not.
    """
    # Every non-blank value is unique (no minimum row count)
    every_value_unique = n_unique == n_rows - n_missing
    if not every_value_unique:
        return False
    return kind != "number" or pd.api.types.is_integer_dtype(series)


# ---------------------------------------------------------------------------
# Step 3: Profile one column
# ---------------------------------------------------------------------------

def profile_column(name: str, raw_series: pd.Series, n_rows: int):
    """Return (markdown lines with details, list of warning strings)."""
    lines: list[str] = []
    warnings: list[str] = []

    # Blank text (empty or spaces-only) counts as missing in every check below
    series, n_empty, n_spaces_only = blank_text_to_missing(raw_series)
    n_blank_text = n_empty + n_spaces_only

    kind = describe_kind(series)
    n_missing = series.isna().sum()
    n_unique = series.nunique(dropna=True)
    likely_id = is_likely_id(series, kind, n_rows, n_missing, n_unique)

    lines.append(f"### `{name}`")
    lines.append(f"- Kind: **{kind}** (stored as `{series.dtype}`)")

    # Missing line: say how many of the blanks were spaces-only text
    missing_line = f"- Missing: {n_missing:,} ({n_missing / n_rows:.1%})"
    if n_blank_text:
        missing_line += (
            f" | includes {n_blank_text:,} blank text cells "
            f"({n_spaces_only:,} whitespace-only, {n_empty:,} empty)"
        )
    lines.append(missing_line)
    lines.append(f"- Unique values: {n_unique:,}")

    # --- Warnings that apply to every kind of column ---
    if n_missing / n_rows > HIGH_MISSING_SHARE:
        warnings.append(f"`{name}`: {n_missing / n_rows:.0%} missing")
    if n_blank_text:
        warnings.append(
            f"`{name}`: {n_blank_text:,} blank text cells counted as missing "
            f"({n_spaces_only:,} whitespace-only, {n_empty:,} empty)"
        )
    if n_unique == 1:
        warnings.append(f"`{name}`: only one value, may be useless for analysis")
    # The ID warning needs at least 2 non-missing values. Withholding the
    # values (below) has no such minimum; hiding is the safe failure.
    n_non_missing = n_rows - n_missing
    warn_as_id = likely_id and n_non_missing >= 2
    if warn_as_id and kind != "number":
        warnings.append(f"`{name}`: every value is unique, likely an ID column (join key?)")

    # --- Details by kind ---
    # Example values are withheld for identifier columns and free-text columns
    if kind in ("category", "true/false"):
        if likely_id:
            # Identifier columns never list their values
            lines.append("- Values: withheld (all values unique)")
        else:
            lines.append("- Values (exact spelling, with counts):")
            counts = series.value_counts(dropna=False)
            for value, count in counts.items():
                shown = "*(blank)*" if pd.isna(value) else f"`{value}`"
                lines.append(f"  - {shown}: {count:,}")

    elif kind == "number":
        # Whole-number ID columns: min and max would print real ID values, so
        # the summary statistics are withheld too
        if likely_id:
            lines.append("- Min / median / mean / max: withheld (all values unique)")
        else:
            lines.append(
                f"- Min / median / mean / max: {series.min():,.4g} / "
                f"{series.median():,.4g} / {series.mean():,.4g} / {series.max():,.4g}"
            )
        n_zero = (series == 0).sum()
        n_negative = (series < 0).sum()
        lines.append(f"- Zeros: {n_zero:,} | Negatives: {n_negative:,}")
        if n_negative > 0:
            warnings.append(f"`{name}`: {n_negative:,} negative values (refunds? errors?)")
        if warn_as_id:
            warnings.append(f"`{name}`: every value unique whole number, possibly an ID, not a measure")

    elif kind == "date":
        lines.append(f"- Earliest: {series.min()} | Latest: {series.max()}")

    else:  # free text
        # Never print example values from free text; identifier wording wins if both apply
        if likely_id:
            lines.append("- Examples: withheld (all values unique)")
        else:
            lines.append("- Examples: withheld (free text)")
        text = series.dropna().astype(str)
        if not text.empty:
            lines.append(f"- Length range: {text.str.len().min()} to {text.str.len().max()} characters")

    # --- Text-specific quality checks (categories and free text) ---
    if kind in ("category", "text"):
        text = series.dropna().astype(str)

        # Extra spaces at the start or end break filters and joins
        n_padded = (text != text.str.strip()).sum()
        if n_padded:
            warnings.append(f"`{name}`: {n_padded:,} values have extra spaces at the start/end")

        # Same value, different capitalization (e.g. 'Email' vs 'email')
        if text.nunique() != text.str.strip().str.lower().nunique():
            warnings.append(f"`{name}`: same values appear with different capitalization/spacing")

        # Dates or numbers hiding as text
        if share_parsing_as_numbers(series) >= PARSE_SUCCESS_SHARE:
            warnings.append(f"`{name}`: looks like numbers stored as text, convert before math")
        elif share_parsing_as_dates(series) >= PARSE_SUCCESS_SHARE:
            dates = pd.to_datetime(text, errors="coerce", format="mixed")
            lines.append(f"- Looks like dates: {dates.min()} to {dates.max()}")
            warnings.append(f"`{name}`: looks like dates stored as text, convert before use")

    lines.append("")  # blank line between columns
    return lines, warnings


# ---------------------------------------------------------------------------
# Step 4: Build the full report
# ---------------------------------------------------------------------------

def build_report(df: pd.DataFrame, source: Path) -> str:
    n_rows, n_cols = df.shape
    # Duplicate check compares the raw cells, as it always has
    n_duplicate_rows = df.duplicated().sum()

    out: list[str] = [
        f"# Data dictionary: `{source.name}`",
        "",
        "## Overview",
        f"- Rows: {n_rows:,}",
        f"- Columns: {n_cols}",
        f"- Fully duplicated rows: {n_duplicate_rows:,}",
        f"- Memory: {df.memory_usage(deep=True).sum() / 1e6:.1f} MB",
        "- **What one row means (grain):** _fill in by hand_",
        "",
        "## Column summary",
        "",
        "| Column | Kind | Missing | Unique |",
        "|---|---|---|---|",
    ]

    # Summary table uses the same blank-as-missing rule as the details below
    for col in df.columns:
        cleaned_series, _, _ = blank_text_to_missing(df[col])
        out.append(
            f"| `{col}` | {describe_kind(cleaned_series)} | {cleaned_series.isna().mean():.1%} "
            f"| {cleaned_series.nunique(dropna=True):,} |"
        )

    # Profile every column, collecting warnings as we go
    detail_lines: list[str] = []
    all_warnings: list[str] = []
    if n_duplicate_rows:
        all_warnings.append(f"{n_duplicate_rows:,} fully duplicated rows")

    for col in df.columns:
        lines, warnings = profile_column(str(col), df[col], n_rows)
        detail_lines.extend(lines)
        all_warnings.extend(warnings)

    # Warnings go near the top so they get read
    out += ["", "## Warnings to review", ""]
    out += [f"- {w}" for w in all_warnings] if all_warnings else ["- None found."]
    out += ["", "## Column details", ""] + detail_lines

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Step 5: Command-line entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Profile a data file into a Markdown data dictionary.")
    parser.add_argument("data_file", type=Path)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--sheet", default=None)
    args = parser.parse_args()

    if not args.data_file.exists():
        sys.exit(f"File not found: {args.data_file}")

    df = load_data(args.data_file, args.sheet)
    report = build_report(df, args.data_file)

    out_path = args.out or Path(f"data_dictionary_{args.data_file.stem}.md")
    out_path.write_text(report, encoding="utf-8")
    print(f"Saved data dictionary to {out_path} ({len(df):,} rows, {df.shape[1]} columns)")


if __name__ == "__main__":
    main()
