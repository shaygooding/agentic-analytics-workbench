# Telco churn: how long do customers stay? (Kaplan-Meier demo)

A timed team demo. It asks how long customers stay before they leave, and
whether that differs by contract type and internet service. The method is
Kaplan-Meier survival analysis (curves that show the share of customers
still staying at each month). Scope: GitHub issue #6 (local copy in `ISSUE.md`).

## Data
- **Source:** IBM Sample Datasets, "Telco Customer Churn", as posted on Kaggle:
  <https://www.kaggle.com/datasets/blastchar/telco-customer-churn>. Licence: not verified.
- **Download:** get `WA_Fn-UseC_-Telco-Customer-Churn.csv` from the Kaggle page
  and save it to `data/raw/`. Raw and processed data are not committed.

## Rebuild everything
From this folder, on Windows (Git Bash):

```bash
python -m venv .venv
.venv/Scripts/python -m pip install pandas==2.3.3 matplotlib==3.11.2 lifelines==0.30.3 numpy==2.5.5 scipy==1.18.1
.venv/Scripts/python scripts/01_clean.py        # raw CSV -> data/processed/telco_clean.csv
.venv/Scripts/python scripts/02_km_survival.py  # KM tables -> data/processed/results/
PYTHONIOENCODING=utf-8 .venv/Scripts/python scripts/03_charts.py  # charts -> figures/ (encoding: shared helper prints a non-ASCII arrow)
```

Render the report (Quarto 1.11.9; not on PATH, so use the full path), from this folder:

```bash
"C:\Program Files\Quarto\bin\quarto.exe" render report/report.qmd
```

Python 3.12.10. The chart script imports `shared/viz_utils.py` from the repo root,
so run it inside a full clone of the repo.

## What's here
`DATA_NOTES.md` (data checks), `RESULTS_NOTES.md` (statistics notes),
`figures/` (+ `QA_LOG.md`), `report/report.qmd` (report source, styled by `report/reference.docx`: Letter, 1in margins, 11pt Calibri, page-number footer; renders to
`report/report.docx`: page 1 text and table, then the Figures section) and `report/TRACE.md`
(number sources), `REVIEW.md`, `RUN_LOG.md` (timing).

## Notes kept out of the report
- **Two-year CI at 12 and 24 months:** no two-year customer left before
  month 25, so lifelines prints a 1.0 to 1.0 interval there. It is not a
  real range and is not shown.
- **Left truncation source:** "Churn = Yes covers only customers who left in
  the last month" comes from the dataset description (see `ISSUE.md`); the
  file has no snapshot date to confirm it.
- **Licence:** not verified (credit only).
- **Number sources:** every number in the report traces to a results table
  in `report/TRACE.md`.
