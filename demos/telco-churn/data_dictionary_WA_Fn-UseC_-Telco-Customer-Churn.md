# Data dictionary: `WA_Fn-UseC_-Telco-Customer-Churn.csv`

## Overview
- Rows: 7,043
- Columns: 21
- Fully duplicated rows: 0
- Memory: 7.2 MB
- **What one row means (grain):** _fill in by hand_

## Column summary

| Column | Kind | Missing | Unique |
|---|---|---|---|
| `customerID` | text | 0.0% | 7,043 |
| `gender` | category | 0.0% | 2 |
| `SeniorCitizen` | number | 0.0% | 2 |
| `Partner` | category | 0.0% | 2 |
| `Dependents` | category | 0.0% | 2 |
| `tenure` | number | 0.0% | 73 |
| `PhoneService` | category | 0.0% | 2 |
| `MultipleLines` | category | 0.0% | 3 |
| `InternetService` | category | 0.0% | 3 |
| `OnlineSecurity` | category | 0.0% | 3 |
| `OnlineBackup` | category | 0.0% | 3 |
| `DeviceProtection` | category | 0.0% | 3 |
| `TechSupport` | category | 0.0% | 3 |
| `StreamingTV` | category | 0.0% | 3 |
| `StreamingMovies` | category | 0.0% | 3 |
| `Contract` | category | 0.0% | 3 |
| `PaperlessBilling` | category | 0.0% | 2 |
| `PaymentMethod` | category | 0.0% | 4 |
| `MonthlyCharges` | number | 0.0% | 1,585 |
| `TotalCharges` | text | 0.2% | 6,530 |
| `Churn` | category | 0.0% | 2 |

## Warnings to review

- `customerID`: every value is unique, likely an ID column (join key?)
- `TotalCharges`: 11 blank text cells counted as missing (11 whitespace-only, 0 empty)
- `TotalCharges`: looks like numbers stored as text, convert before math

## Column details

### `customerID`
- Kind: **text** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 7,043
- Examples: withheld (all values unique)
- Length range: 10 to 10 characters

### `gender`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `Male`: 3,555
  - `Female`: 3,488

### `SeniorCitizen`
- Kind: **number** (stored as `int64`)
- Missing: 0 (0.0%)
- Unique values: 2
- Min / median / mean / max: 0 / 0 / 0.1621 / 1
- Zeros: 5,901 | Negatives: 0

### `Partner`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `No`: 3,641
  - `Yes`: 3,402

### `Dependents`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `No`: 4,933
  - `Yes`: 2,110

### `tenure`
- Kind: **number** (stored as `int64`)
- Missing: 0 (0.0%)
- Unique values: 73
- Min / median / mean / max: 0 / 29 / 32.37 / 72
- Zeros: 11 | Negatives: 0

### `PhoneService`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `Yes`: 6,361
  - `No`: 682

### `MultipleLines`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 3,390
  - `Yes`: 2,971
  - `No phone service`: 682

### `InternetService`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `Fiber optic`: 3,096
  - `DSL`: 2,421
  - `No`: 1,526

### `OnlineSecurity`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 3,498
  - `Yes`: 2,019
  - `No internet service`: 1,526

### `OnlineBackup`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 3,088
  - `Yes`: 2,429
  - `No internet service`: 1,526

### `DeviceProtection`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 3,095
  - `Yes`: 2,422
  - `No internet service`: 1,526

### `TechSupport`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 3,473
  - `Yes`: 2,044
  - `No internet service`: 1,526

### `StreamingTV`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 2,810
  - `Yes`: 2,707
  - `No internet service`: 1,526

### `StreamingMovies`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `No`: 2,785
  - `Yes`: 2,732
  - `No internet service`: 1,526

### `Contract`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 3
- Values (exact spelling, with counts):
  - `Month-to-month`: 3,875
  - `Two year`: 1,695
  - `One year`: 1,473

### `PaperlessBilling`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `Yes`: 4,171
  - `No`: 2,872

### `PaymentMethod`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 4
- Values (exact spelling, with counts):
  - `Electronic check`: 2,365
  - `Mailed check`: 1,612
  - `Bank transfer (automatic)`: 1,544
  - `Credit card (automatic)`: 1,522

### `MonthlyCharges`
- Kind: **number** (stored as `float64`)
- Missing: 0 (0.0%)
- Unique values: 1,585
- Min / median / mean / max: 18.25 / 70.35 / 64.76 / 118.8
- Zeros: 0 | Negatives: 0

### `TotalCharges`
- Kind: **text** (stored as `object`)
- Missing: 11 (0.2%) | includes 11 blank text cells (11 whitespace-only, 0 empty)
- Unique values: 6,530
- Examples: withheld (free text)
- Length range: 2 to 7 characters

### `Churn`
- Kind: **category** (stored as `object`)
- Missing: 0 (0.0%)
- Unique values: 2
- Values (exact spelling, with counts):
  - `No`: 5,174
  - `Yes`: 1,869
