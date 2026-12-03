---
name: data-profiler
description: Profile any tabular dataset (CSV, Excel, Parquet) into a data dictionary covering column types, missing values, exact category values, numeric ranges, date ranges, likely ID columns, and data quality warnings. Use this whenever new data arrives, before any analysis, when writing DATA_NOTES.md, when unsure of exact column names or category spellings, or when a result looks suspicious and the data needs re-checking.
---

# Data Profiler

Creates a data dictionary for a dataset so no agent ever has to guess column
names, category spellings, or value ranges.

## How to use

Run the script; don't profile by eye. It handles the same checks the same way
every time.

```bash
python .claude/skills/data-profiler/scripts/profile_data.py <path-to-data-file> [--out <output.md>]
```

- If `--out` is not given, the dictionary is saved next to the project as
  `data_dictionary_<filename>.md` in the current folder.
- Supported: `.csv`, `.tsv`, `.xlsx`, `.xls`, `.parquet`.
- For Excel files with several sheets, it profiles the first sheet; pass
  `--sheet <name>` for another one.

Requires `pandas` (plus `openpyxl` for Excel, `pyarrow` for Parquet).

## What the output contains

1. **Overview** — rows, columns, duplicate rows, memory size.
2. **Column summary table** — type, % missing, number of unique values.
3. **Column details**:
   - **Categories** (15 or fewer unique values): every value with its count,
     spelled exactly as stored. Use these exact spellings when filtering.
     Columns where every value is unique show "withheld (all values unique)" instead.
   - **Numbers:** min, median, mean, max, and count of zeros and negatives.
   - **Dates:** earliest and latest date (also detects dates stored as text).
   - **Text:** length range only. Example values are withheld (see below).
4. **Warnings** — things worth a human look: likely ID columns, columns with
   one constant value, extra spaces, the same category in different
   capitalization, numbers stored as text, heavy missingness, blank text cells.

## Two built-in rules

1. **No example values for identifiers or free text.** A likely identifier
   column (every non-blank value is unique, the same test as the ID warning,
   with no minimum row count) or a free-text column never has its values
   printed. The report says `withheld (all values unique)` or
   `withheld (free text)`. For whole-number identifier columns, the
   min/median/mean/max line is withheld too. The "likely an ID" warning needs
   at least two non-blank values, but withholding has no minimum. This keeps real
   customer IDs and comments out of reports and notes. If an agent needs to
   see those values, read the raw file in a script and don't paste them into
   notes.
2. **Blank text counts as missing.** Empty cells and cells holding only spaces
   or tabs are counted with the missing values. The Missing line and a warning
   say how many were whitespace-only and how many were empty. Nothing is
   filled in or dropped, and the unique counts and category lists ignore them.
   Note that pandas already reads truly empty CSV fields as missing, so the
   whitespace-only count is the one that matters most in CSV files.

## After running it

1. Read the warnings and decide how to handle each one. Record decisions in
   `DATA_NOTES.md`.
2. Add a plain-English sentence describing what one row means (the grain);
   the script can't know that.
3. When the same kind of data will come back again (e.g. every client's
   Shopify export), save the dictionary into that domain pack so future
   projects can compare new files against it.
