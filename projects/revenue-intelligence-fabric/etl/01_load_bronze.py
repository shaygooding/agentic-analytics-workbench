"""
01_load_bronze.py
-----------------
Loads the raw combined Online Retail II CSV into a DuckDB database
as a "bronze" table: every column kept as text, nothing cleaned.

Run from the project folder:
    python etl/01_load_bronze.py
"""

from pathlib import Path
import duckdb

# ---------------------------------------------------------------
# 1. File locations
# ---------------------------------------------------------------
# Path(__file__) is this script's location. Its parent is etl/,
# and the parent of etl/ is the project folder.
PROJECT_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = PROJECT_DIR / "data" / "raw" / "online_retail_ii_combined.csv"
DB_DIR = PROJECT_DIR / "data" / "duckdb"
DB_PATH = DB_DIR / "revenue.duckdb"

# Row count we expect, from docs/data-profile-raw.md
# (both sheets stacked, before removing the overlap or duplicates)
EXPECTED_ROWS = 1_067_371

# Make the duckdb folder if it doesn't exist yet
DB_DIR.mkdir(parents=True, exist_ok=True)

# Stop early with a clear message if the CSV isn't where we expect
if not CSV_PATH.exists():
    raise FileNotFoundError(f"CSV not found at: {CSV_PATH}")

# ---------------------------------------------------------------
# 2. Connect to (or create) the DuckDB database file
# ---------------------------------------------------------------
con = duckdb.connect(str(DB_PATH))

# ---------------------------------------------------------------
# 3. Load the CSV into the bronze table
# ---------------------------------------------------------------
# - all_varchar = true: read every column as text (no type guessing)
# - header = true: first row holds the column names
# - We add two "lineage" columns (where the data came from and when),
#   a common habit in data engineering so every row can be traced.
# - CREATE OR REPLACE lets you safely re-run this script.
# - as_posix() gives forward slashes, which DuckDB handles reliably.
con.execute(f"""
    CREATE OR REPLACE TABLE bronze_online_retail AS
    SELECT
        *,
        '{CSV_PATH.name}'   AS _source_file,
        current_timestamp   AS _loaded_at
    FROM read_csv(
        '{CSV_PATH.as_posix()}',
        header = true,
        all_varchar = true
    );
""")

# ---------------------------------------------------------------
# 4. Checks: did everything arrive?
# ---------------------------------------------------------------
# 4a. Total row count vs. the raw profile
row_count = con.execute(
    "SELECT COUNT(*) FROM bronze_online_retail"
).fetchone()[0]

print(f"Rows loaded:   {row_count:,}")
print(f"Rows expected: {EXPECTED_ROWS:,}")
print("Match:", "YES" if row_count == EXPECTED_ROWS else "NO - check this")

# 4b. Column names and types (all should be VARCHAR except _loaded_at)
print("\nColumns:")
for col_name, col_type, *_ in con.execute(
    "DESCRIBE bronze_online_retail"
).fetchall():
    print(f"  {col_name:<20} {col_type}")

# 4c. Rows per source sheet (should be one row per Excel sheet)
print("\nRows per source_sheet:")
for sheet, n in con.execute("""
    SELECT source_sheet, COUNT(*) AS n
    FROM bronze_online_retail
    GROUP BY source_sheet
    ORDER BY source_sheet
""").fetchall():
    print(f"  {sheet:<20} {n:,}")

# 4d. A few sample rows, to eyeball the raw values
print("\nSample rows:")
print(con.execute("SELECT * FROM bronze_online_retail LIMIT 3").df().to_string())

# Always close the connection so the file isn't left locked
con.close()
print(f"\nDatabase saved at: {DB_PATH}")