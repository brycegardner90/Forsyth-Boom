"""
Script 4 — Build SQLite Database
Project: The Forsyth Boom
Loads all cleaned CSVs into a single SQLite database: forsyth_boom.db
Open this in DB Browser for SQLite to run queries and export for Power BI.
"""

import sqlite3
import pandas as pd
import os

CLEAN_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'cleaned')
DB_PATH   = os.path.join(os.path.dirname(__file__), '..', 'forsyth_boom.db')

# Remove existing DB to rebuild clean
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print(f"Removed existing database.")

conn = sqlite3.connect(DB_PATH)
print(f"Created: forsyth_boom.db\n")


def load_table(csv_filename, table_name):
    """Load a cleaned CSV into a SQLite table."""
    path = os.path.join(CLEAN_DIR, csv_filename)
    if not os.path.exists(path):
        print(f"  ⚠️  Skipping {table_name} — {csv_filename} not found")
        return
    df = pd.read_csv(path)
    df.to_sql(table_name, conn, if_exists='replace', index=False)
    print(f"  ✅ {table_name}: {len(df)} rows loaded")


print("=== Loading tables into forsyth_boom.db ===")
load_table('county_population_clean.csv',  'county_population')
load_table('zip_population_clean.csv',     'zip_population')
load_table('cbp_totals_clean.csv',         'business_totals')
load_table('cbp_by_size_clean.csv',        'business_by_size')


# ──────────────────────────────────────────────
# Create derived/summary views for Power BI
# ──────────────────────────────────────────────
print("\n=== Creating SQL Views ===")

views = {

'vw_forsyth_growth_summary': """
CREATE VIEW IF NOT EXISTS vw_forsyth_growth_summary AS
SELECT
    year,
    population,
    median_household_income,
    employed_civilians,
    median_home_value,
    median_age,
    LAG(population) OVER (ORDER BY year) AS prev_population,
    ROUND(
        (population - LAG(population) OVER (ORDER BY year)) * 100.0
        / LAG(population) OVER (ORDER BY year), 2
    ) AS pop_growth_pct
FROM county_population
WHERE county_name = 'Forsyth'
ORDER BY year
""",

'vw_county_comparison': """
CREATE VIEW IF NOT EXISTS vw_county_comparison AS
SELECT
    year,
    county_name,
    population,
    median_household_income,
    median_home_value
FROM county_population
ORDER BY county_name, year
""",

'vw_business_summary_by_year': """
CREATE VIEW IF NOT EXISTS vw_business_summary_by_year AS
SELECT
    year,
    SUM(CASE WHEN naics_code = '00' OR naics_code IS NULL THEN establishments ELSE 0 END) AS total_establishments,
    SUM(CASE WHEN naics_code = '00' OR naics_code IS NULL THEN total_employees ELSE 0 END)  AS total_employees,
    SUM(CASE WHEN naics_code = '00' OR naics_code IS NULL THEN annual_payroll_dollars ELSE 0 END) AS total_payroll
FROM business_totals
GROUP BY year
ORDER BY year
""",

'vw_small_vs_large': """
CREATE VIEW IF NOT EXISTS vw_small_vs_large AS
SELECT
    year,
    size_category,
    SUM(establishments) AS establishments
FROM business_by_size
WHERE size_category IN ('Small (<50 employees)', 'Large (50+ employees)')
GROUP BY year, size_category
ORDER BY year, size_category
""",

'vw_zip_heatmap': """
CREATE VIEW IF NOT EXISTS vw_zip_heatmap AS
SELECT
    year,
    zip_code,
    zip_label,
    population,
    median_household_income,
    median_home_value
FROM zip_population
ORDER BY zip_code, year
"""

}

for view_name, ddl in views.items():
    try:
        conn.execute(ddl)
        print(f"  ✅ View created: {view_name}")
    except Exception as e:
        print(f"  ⚠️  {view_name}: {e}")

conn.commit()


# ──────────────────────────────────────────────
# Print table summary
# ──────────────────────────────────────────────
print("\n=== Database Summary ===")
cursor = conn.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table','view') ORDER BY type, name")
for row in cursor.fetchall():
    obj_type = "TABLE" if row[1] == 'table' else "VIEW "
    print(f"  {obj_type}: {row[0]}")

conn.close()
print(f"\n✅ Database ready: forsyth_boom.db")
print("Open in DB Browser for SQLite to explore and export CSVs for Power BI.")
