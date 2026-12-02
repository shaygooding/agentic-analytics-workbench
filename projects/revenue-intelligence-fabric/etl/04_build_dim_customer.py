"""
04_build_dim_customer.py
Runs sql/02_dim_customer.sql against DuckDB, then checks dim_customer:
row count, unique keys, the Unknown row, and the flag counts.
Run from the project folder: python etl/04_build_dim_customer.py
"""
import os
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
# Database path. Default: the project database. REVENUE_DB_PATH (optional) points at a
# copy, for rebuild tests only. Leave it unset for the real run.
DB_PATH = Path(os.environ.get("REVENUE_DB_PATH", str(PROJECT_DIR / "data" / "duckdb" / "revenue.duckdb")))
SQL_PATH = PROJECT_DIR / "sql" / "02_dim_customer.sql"

con = duckdb.connect(str(DB_PATH))
con.execute(SQL_PATH.read_text(encoding="utf-8"))
print("Built dim_customer\n")


def count(query):
    """Run a query that returns one number and give back that number."""
    return con.execute(query).fetchone()[0]


# --- Structure checks ---
# Expected: one row per distinct known customer in valid lines, plus 1 Unknown row
expected_known = count("""
    SELECT COUNT(DISTINCT customer_id) FROM silver_transactions
    WHERE is_valid_sale_line AND customer_id IS NOT NULL
""")
dim_rows = count("SELECT COUNT(*) FROM dim_customer")
distinct_keys = count("SELECT COUNT(DISTINCT customer_key) FROM dim_customer")
unknown_rows = count("SELECT COUNT(*) FROM dim_customer WHERE customer_key = -1")

print(f"{'Dim rows':<45}{dim_rows:>10,}   expected {expected_known + 1:,} ({expected_known:,} + Unknown)")
print(f"{'Distinct keys (must equal dim rows)':<45}{distinct_keys:>10,}")
print(f"{'Unknown (-1) rows':<45}{unknown_rows:>10,}   expected 1")

# --- How many customers bought under more than one country? ---
multi_country = count("""
    SELECT COUNT(*) FROM (
        SELECT customer_id FROM silver_transactions
        WHERE is_valid_sale_line AND customer_id IS NOT NULL
        GROUP BY customer_id
        HAVING COUNT(DISTINCT country) > 1
    ) t
""")
print(f"{'Customers with 2+ countries (first used)':<45}{multi_country:>10,}")

# --- Flag counts (known customers only) ---
print("\nFlags (known customers only):")
for label, query in [
    ("Repeat customers (2+ orders)",
     "SELECT COUNT(*) FROM dim_customer WHERE customer_key <> -1 AND order_count >= 2"),
    ("Dec 2009 cohort (excluded)",
     "SELECT COUNT(*) FROM dim_customer WHERE is_cohort_excluded"),
    ("Funnel eligible",
     "SELECT COUNT(*) FROM dim_customer WHERE is_funnel_eligible"),
    ("Churn status = churned",
     "SELECT COUNT(*) FROM dim_customer WHERE churn_status = 'churned'"),
    ("Churn status = censored",
     "SELECT COUNT(*) FROM dim_customer WHERE churn_status = 'censored'"),
]:
    print(f"  {label:<43}{count(query):>10,}")

repeat_rate = count("""
    SELECT AVG(CASE WHEN order_count >= 2 THEN 1.0 ELSE 0.0 END)
    FROM dim_customer WHERE customer_key <> -1
""")
print(f"\n{'Repeat rate (known customers)':<45}{repeat_rate:>10.1%}   profile said ~72.4%")

con.close()