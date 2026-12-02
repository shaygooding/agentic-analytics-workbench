# Revenue Intelligence: Online Retail II

**The short version:** this project cleans a public set of online-shop sales
records and builds tidy customer and product tables from them. The cleaning
and the two tables are built and checked. The deeper analysis (customer
retention, purchase funnel, churn) is **planned, not built**.

**Status:** In progress. Results are added only after each step is built.

## What is built so far

The data moves through three layers, all stored in a local DuckDB database
(DuckDB is a small database that lives in one file on your computer).

| Layer | What it holds | Script |
|---|---|---|
| Bronze | The raw records, loaded as-is | `etl/01_load_bronze.py` |
| Silver | Cleaned sale lines (`silver_transactions`) | `etl/03_build_silver.py` |
| Dimension tables | One row per customer (`dim_customer`) and one row per product (`dim_product`) | `etl/04_build_dim_customer.py`, `etl/05_build_dim_product.py` |
| Gold tables | Sales lines (`fact_sales`), cancellation lines (`fact_cancellations`) and one row per day (`dim_date`), reconciled to the recorded totals | `etl/07_build_dim_date.py`, `etl/08_build_fact_sales.py`, `etl/09_add_dim_customer_minus2.py`, `etl/10_build_fact_cancellations.py`, checked by `etl/11_check_gold.py` |

Each build step runs a SQL file: `etl/03_build_silver.py` runs
`sql/01_clean_transactions.sql`, `etl/04_build_dim_customer.py` runs
`sql/02_dim_customer.sql`, `etl/05_build_dim_product.py` runs
`sql/03_dim_product.sql`, and the gold steps run `sql/04` to `sql/07`. The Python
then checks the result.

Gold money (`price`, `line_amount`) is exact DECIMAL(18,3), not floating point.
Every gold check and the reconciliation are in `docs/gold-reconciliation.md`.
`etl/06_record_prebuild_counts.py` is a read-only pre-build count that records
the order figures before the gold tables are built.

Supporting work:

- `analysis/00_profile_raw.py` profiles the raw file and writes a combined CSV.
- `etl/02_dq_checks_bronze.py` runs data quality (DQ) checks on the bronze table.
- `analysis/01` to `analysis/05` are check scripts that test specific
  questions (purchase gaps, text encoding, a voucher line, case codes,
  unknown product codes).
- `docs/` holds the written record: metric definitions, reconciliation
  documents (row counts that must add up from one layer to the next), the
  data quality log, and issue 001 (unknown product codes).

### Row counts, in plain words

- The raw file has 1,067,371 rows (`docs/silver-reconciliation.md`, line 13).
- After removing rows that appear in both yearly sheets (22,523) and exact
  duplicate rows (11,812), 1,033,036 remain (lines 14 and 15, same doc).
- Of those, 1,003,343 are valid sale lines (line 34, same doc).
- `dim_customer` has 5,853 rows: 5,852 known customers plus one "Unknown"
  row (`docs/model-reconciliation.md`, line 16).
- `dim_product` has 4,739 rows, one per product code
  (`docs/model-reconciliation.md`, line 50).

## Planned, not built

Nothing in this list exists yet. Do not rely on it.

- Cohort retention (do customers who first bought in the same month keep buying?).
- Purchase funnel.
- Churn drivers (what is linked to customers going quiet).
- A Power BI model and report. How the data reaches Power BI is still being
  decided.

## Data source

- **Dataset:** Online Retail II, UCI Machine Learning Repository.
  https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **What it covers:** per the UCI page, "all the transactions occurring for a
  UK-based and registered, non-store online retail between 01/12/2009 and
  09/12/2011." It was donated on 9/20/2019.
- **License:** "This dataset is licensed under a Creative Commons Attribution
  4.0 International (CC BY 4.0) license."
  https://creativecommons.org/licenses/by/4.0/legalcode
- **Citation:** Chen, D. (2012). Online Retail II [Dataset]. UCI Machine
  Learning Repository. https://doi.org/10.24432/C5CG6D.
- These details were read from the UCI page on 2026-11-09.
- **Changes made.** This project modified the data. We dropped rows from the
  overlap between the two yearly sheets (22,523 rows) and exact duplicate rows
  (11,812 rows), and we added invoice-type and valid-sale flags
  (`docs/silver-reconciliation.md`, lines 14, 15 and 8; flag names
  `invoice_type` and `is_valid_sale_line` at `sql/01_clean_transactions.sql`,
  lines 66 and 86). Counts in this README
  come from the cleaned data, not the original file. The creator and UCI do
  not endorse this project.

### How to get the data

1. Open the UCI page above and download the dataset (a zip file).
2. Unzip it. The file you need is `online_retail_II.xlsx`.
3. Put it in `data/raw/` inside this project folder.

## Why the data is not in git

The dataset is public, so secrecy is not the reason. The data stays out of
git because of:

- **Size.** Measured locally on 2026-11-09: `data/raw/online_retail_II.xlsx`
  is 44 MB (the UCI page lists it as 43.5 MB),
  `data/raw/online_retail_ii_combined.csv` is 105 MB, and
  `data/duckdb/revenue.duckdb` is about 92 MB (96,743,424 bytes).
- **Binary files.** Files such as Power BI's `.abf` cache cannot be
  compared or merged line by line.
- **Reproducibility.** Anyone can rebuild everything from the download plus
  the scripts in this folder.

There is **one privacy reason**. Product descriptions are free text and can
contain staff first names. This was found in issue 001
(`docs/issues/001-unknown-product-codes.md`). One staff name was redacted
from `docs/data-profile-raw.md` in commit f59bcbd.

## How to rebuild

Run each script from the project folder, in this order:

1. `python analysis/00_profile_raw.py`

   **Privacy warning.** Running this step rewrites `docs/data-profile-raw.md`.
   It brings back a staff first name that was redacted in commit f59bcbd,
   because the script copies example product descriptions into that file
   (the non-product stock code table, `analysis/00_profile_raw.py`, lines
   192 and 196; the file is overwritten at line 285). Do not commit
   `docs/data-profile-raw.md` after a rebuild without checking it. The
   script's own header calls the report "safe to commit" (line 13); after a
   rebuild, that is not true. A code fix is planned (`analysis/00` will
   redact the name itself). It is not done yet.
2. `python etl/01_load_bronze.py`
3. `python etl/02_dq_checks_bronze.py`
4. `python etl/03_build_silver.py`
5. `python etl/04_build_dim_customer.py`
6. `python etl/05_build_dim_product.py`
7. `python etl/06_record_prebuild_counts.py` (read-only; records the order counts and C-line figures before the gold build. Pre-build only. If the -2 row or any gold table (`dim_date`, `fact_sales`, `fact_cancellations`) already exists, it prints "post-build state; pre-build targets don't apply", exits with code 0, and writes no CSV. The previous `prebuild_counts.csv` is left as it is.)
8. `python etl/07_build_dim_date.py` (builds `dim_date`)
9. `python etl/08_build_fact_sales.py` (builds `fact_sales`; proves the DECIMAL scale is lossless first)
10. `python etl/09_add_dim_customer_minus2.py` (appends the one -2 row to `dim_customer`; its own step)
11. `python etl/10_build_fact_cancellations.py` (builds `fact_cancellations`; needs step 10 first)
12. `python etl/11_check_gold.py` (all gold checks; read-only; stops on any FAIL)

**Re-run warning.** If you re-run step 5 (`etl/04_build_dim_customer.py`), you must
then re-run steps 10, 11 and 12 as well. `etl/04` replaces `dim_customer` and drops
the -2 row. Without it, the 87 cancellation lines stop matching `dim_customer`.
Step 10 (`etl/09`) puts the row back; step 12 (`etl/11`) fails loudly if it is missing. Step 7 then exits early (post-build state), which is expected and does not change the saved CSV.

**Test copy (optional).** To rehearse steps 5 to 12 without touching the real database, copy `data/duckdb/revenue.duckdb`, drop the gold tables (`dim_date`, `fact_sales`, `fact_cancellations`) in the copy so that step 7 runs fully, then set the environment variable `REVENUE_DB_PATH` to the copy's path before running the steps. Unset it for the real run. The variable only changes the database path. Steps 7 and 12 still write their CSVs to `data/processed/results/`.

The check scripts `analysis/01` to `analysis/05` can be run after step 6
(`analysis/01` needs only the combined CSV from step 1).

The scripts need Python with `duckdb` and `pandas`. The profile step also
needs `openpyxl` (`analysis/00_profile_raw.py`, line 21: "Needs: pandas,
openpyxl"). **There is no `requirements.txt` yet, so library versions are
not pinned.** A rebuild on newer libraries may behave differently.

## Limitations

- **Missing customer IDs.** 226,760 of 1,003,343 valid sale lines (22.6%)
  have no `customer_id` (`docs/silver-reconciliation.md`, line 35). They are
  kept for revenue totals but left out of customer metrics, so any customer
  result describes only the lines that have an ID.
- **Free-text descriptions.** They can contain staff notes or names. Do not
  paste raw description text into shared documents without checking it.
- **Cancellation-only products.** 14 of the 4,739 product codes in
  `dim_product` appear only on cancellation lines and never on a valid sale
  line (`docs/model-reconciliation.md`, lines 50 and 70). We do not know what these are.
- **One retailer.** Per the UCI page, the data covers a "UK-based and
  registered, non-store online retail" between 01/12/2009 and 09/12/2011, so
  results may not apply to other businesses or years.
