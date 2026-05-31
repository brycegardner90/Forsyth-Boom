-- ============================================================
-- Forsyth Boom — Analysis Queries
-- Project 5 of 5 | Tools: Python · SQLite · Power BI
-- Run these in DB Browser for SQLite after building the database
-- ============================================================


-- ============================================================
-- DASHBOARD 1: The Forsyth Story
-- Population & economic growth, benchmarked vs neighbors
-- ============================================================

-- Query 1A: Forsyth population growth year over year
SELECT
    year,
    population,
    median_household_income,
    median_home_value,
    employed_civilians,
    ROUND(
        (population - LAG(population) OVER (ORDER BY year)) * 100.0
        / LAG(population) OVER (ORDER BY year), 2
    ) AS yoy_pop_growth_pct
FROM county_population
WHERE county_name = 'Forsyth'
ORDER BY year;


-- Query 1B: All 4 counties side by side — population comparison
SELECT
    year,
    MAX(CASE WHEN county_name = 'Forsyth'  THEN population END) AS forsyth_pop,
    MAX(CASE WHEN county_name = 'Cherokee' THEN population END) AS cherokee_pop,
    MAX(CASE WHEN county_name = 'Hall'     THEN population END) AS hall_pop,
    MAX(CASE WHEN county_name = 'Gwinnett' THEN population END) AS gwinnett_pop
FROM county_population
GROUP BY year
ORDER BY year;


-- Query 1C: Median household income comparison across counties
SELECT
    year,
    county_name,
    median_household_income,
    median_home_value
FROM county_population
WHERE median_household_income IS NOT NULL
ORDER BY county_name, year;


-- Query 1D: Forsyth growth milestones (index to 2010 = 100)
-- Use as a normalized growth index for clean line chart
SELECT
    year,
    population,
    ROUND(population * 100.0 / FIRST_VALUE(population) OVER (ORDER BY year), 1) AS pop_index_2010,
    median_household_income,
    ROUND(median_household_income * 100.0 / FIRST_VALUE(median_household_income) OVER (ORDER BY year), 1) AS income_index_2010
FROM county_population
WHERE county_name = 'Forsyth'
  AND year >= 2010
ORDER BY year;


-- ============================================================
-- DASHBOARD 2: Small vs Big Business
-- Establishment counts, size bands, industry breakdown
-- ============================================================

-- Query 2A: Total establishments and employees over time
SELECT
    year,
    SUM(establishments) AS total_establishments,
    SUM(total_employees)  AS total_employees,
    ROUND(SUM(annual_payroll_dollars) / 1000000.0, 2) AS total_payroll_millions
FROM business_totals
WHERE naics_code = '00'   -- code 00 = total all industries
   OR naics_code IS NULL
GROUP BY year
ORDER BY year;


-- Query 2B: Small vs large business count by year
SELECT
    year,
    size_category,
    SUM(establishments) AS establishments
FROM business_by_size
WHERE size_category IN ('Small (<50 employees)', 'Large (50+ employees)')
GROUP BY year, size_category
ORDER BY year, size_category;


-- Query 2C: Small business share of total (for % metric card)
SELECT
    s.year,
    s.small_estab,
    l.large_estab,
    s.small_estab + l.large_estab AS combined_total,
    ROUND(s.small_estab * 100.0 / (s.small_estab + l.large_estab), 1) AS small_pct
FROM (
    SELECT year, SUM(establishments) AS small_estab
    FROM business_by_size
    WHERE size_category = 'Small (<50 employees)'
    GROUP BY year
) s
JOIN (
    SELECT year, SUM(establishments) AS large_estab
    FROM business_by_size
    WHERE size_category = 'Large (50+ employees)'
    GROUP BY year
) l ON s.year = l.year
ORDER BY s.year;


-- Query 2D: Top industries in Forsyth (most recent year available)
-- Shows which sectors dominate the local economy
SELECT
    naics_code,
    industry_label,
    establishments,
    total_employees,
    ROUND(annual_payroll_dollars / 1000000.0, 2) AS payroll_millions
FROM business_totals
WHERE year = (SELECT MAX(year) FROM business_totals)
  AND naics_code != '00'
  AND naics_code IS NOT NULL
  AND establishments IS NOT NULL
ORDER BY establishments DESC
LIMIT 20;


-- Query 2E: Industry employment change over time (top 5 sectors)
-- Identify which industries drove growth
SELECT
    year,
    industry_label,
    total_employees,
    establishments
FROM business_totals
WHERE naics_code IN (
    -- Top 5 NAICS 2-digit codes by employment — adjust after seeing 2D results
    SELECT naics_code
    FROM business_totals
    WHERE year = (SELECT MAX(year) FROM business_totals)
      AND naics_code != '00'
    ORDER BY total_employees DESC
    LIMIT 5
)
ORDER BY naics_code, year;


-- ============================================================
-- DASHBOARD 3: The Map
-- Zip code level population & income for heat map
-- ============================================================

-- Query 3A: Zip code population by year (full table for Power BI shape map)
SELECT
    year,
    zip_code,
    zip_label,
    population,
    median_household_income,
    median_home_value
FROM zip_population
ORDER BY zip_code, year;


-- Query 3B: Population growth by zip code (most recent vs earliest)
SELECT
    z1.zip_code,
    z1.zip_label,
    z1.population AS earliest_population,
    z2.population AS latest_population,
    z1.year AS start_year,
    z2.year AS end_year,
    ROUND((z2.population - z1.population) * 100.0 / z1.population, 1) AS total_growth_pct
FROM zip_population z1
JOIN zip_population z2
    ON z1.zip_code = z2.zip_code
WHERE z1.year = (SELECT MIN(year) FROM zip_population)
  AND z2.year = (SELECT MAX(year) FROM zip_population)
ORDER BY total_growth_pct DESC;


-- Query 3C: Income by zip — are richer zip codes growing faster?
SELECT
    year,
    zip_code,
    zip_label,
    median_household_income,
    population,
    RANK() OVER (PARTITION BY year ORDER BY median_household_income DESC) AS income_rank
FROM zip_population
WHERE median_household_income IS NOT NULL
ORDER BY zip_code, year;


-- ============================================================
-- BONUS: Data quality checks — run these first
-- ============================================================

-- Check: row counts per table
SELECT 'county_population' AS tbl, COUNT(*) AS rows FROM county_population
UNION ALL
SELECT 'zip_population',          COUNT(*)             FROM zip_population
UNION ALL
SELECT 'business_totals',         COUNT(*)             FROM business_totals
UNION ALL
SELECT 'business_by_size',        COUNT(*)             FROM business_by_size;


-- Check: year coverage per table
SELECT 'county_population' AS tbl, MIN(year), MAX(year) FROM county_population
UNION ALL
SELECT 'zip_population',          MIN(year), MAX(year)  FROM zip_population
UNION ALL
SELECT 'business_totals',         MIN(year), MAX(year)  FROM business_totals
UNION ALL
SELECT 'business_by_size',        MIN(year), MAX(year)  FROM business_by_size;


-- Check: any null populations in Forsyth?
SELECT year, population
FROM county_population
WHERE county_name = 'Forsyth'
  AND population IS NULL;
