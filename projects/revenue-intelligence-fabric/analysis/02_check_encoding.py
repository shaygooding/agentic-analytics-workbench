"""
02_check_encoding.py
The raw profile flagged 'Â£' in descriptions, but the bronze DQ check found 0.
This script counts clean '£' vs stray 'Â' characters and shows examples,
so we can decide whether silver needs an encoding fix.
Run from the project folder: python analysis/02_check_encoding.py
"""
from pathlib import Path
import duckdb

# Build the path to the database relative to this script,
# so it works no matter which folder you run it from
PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb"

# read_only=True: we're only looking, never changing the bronze table
con = duckdb.connect(str(DB_PATH), read_only=True)

# Count rows that contain each character.
# FILTER (WHERE ...) lets one query return two separate counts.
clean_pound, stray_a = con.execute("""
    SELECT
        COUNT(*) FILTER (WHERE Description LIKE '%£%') AS clean_pound,
        COUNT(*) FILTER (WHERE Description LIKE '%Â%') AS stray_a
    FROM bronze_online_retail
""").fetchone()

print(f"Rows with a clean '£': {clean_pound:,}")
print(f"Rows with a stray 'Â': {stray_a:,}")

# Show up to 10 distinct descriptions with either character,
# so we can see what the text actually looks like
print("\nExamples:")
for (desc,) in con.execute("""
    SELECT DISTINCT Description
    FROM bronze_online_retail
    WHERE Description LIKE '%£%' OR Description LIKE '%Â%'
    LIMIT 10
""").fetchall():
    print(f"  {desc}")

con.close()