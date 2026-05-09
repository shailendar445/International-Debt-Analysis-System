-- ============================================================
-- International Debt Analysis System
-- 30 SQL Analytical Queries
-- Database: international_debt_db
-- ============================================================

USE international_debt_db;

-- ============================================================
-- 🔹 BASIC QUERIES (1–10)
-- ============================================================

-- Q1. Retrieve all distinct country names
SELECT DISTINCT country_name
FROM countries
ORDER BY country_name;

-- Q2. Count the total number of countries
SELECT COUNT(DISTINCT country_name) AS total_countries
FROM countries;

-- Q3. Find the total number of indicators
SELECT COUNT(DISTINCT indicator_name) AS total_indicators
FROM indicators;

-- Q4. Display the first 10 records of the dataset
SELECT c.country_name, i.indicator_name, d.debt_value
FROM debt_data d
JOIN countries  c ON d.country_id   = c.country_id
JOIN indicators i ON d.indicator_id = i.indicator_id
LIMIT 10;

-- Q5. Calculate the total global debt
SELECT ROUND(SUM(debt_value), 2) AS total_global_debt
FROM debt_data;

-- Q6. List all unique indicator names
SELECT DISTINCT indicator_name
FROM indicators
ORDER BY indicator_name;

-- Q7. Find the number of records for each country
SELECT c.country_name, COUNT(*) AS record_count
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY record_count DESC;

-- Q8. Display all records where debt is greater than 1 billion USD
SELECT c.country_name, i.indicator_name, d.debt_value
FROM debt_data d
JOIN countries  c ON d.country_id   = c.country_id
JOIN indicators i ON d.indicator_id = i.indicator_id
WHERE d.debt_value > 1000000000
ORDER BY d.debt_value DESC;

-- Q9. Find the minimum, maximum, and average debt values
SELECT
    ROUND(MIN(debt_value), 2) AS min_debt,
    ROUND(MAX(debt_value), 2) AS max_debt,
    ROUND(AVG(debt_value), 2) AS avg_debt
FROM debt_data
WHERE debt_value > 0;

-- Q10. Count total number of records in the dataset
SELECT COUNT(*) AS total_records
FROM debt_data;


-- ============================================================
-- 🔹 INTERMEDIATE QUERIES (1–10)
-- ============================================================

-- I1. Find the total debt for each country
SELECT c.country_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- I2. Display the top 10 countries with the highest total debt
SELECT c.country_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_debt DESC
LIMIT 10;

-- I3. Find the average debt per country
SELECT c.country_name, ROUND(AVG(d.debt_value), 2) AS avg_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY avg_debt DESC;

-- I4. Calculate total debt for each indicator
SELECT i.indicator_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN indicators i ON d.indicator_id = i.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC;

-- I5. Identify the indicator contributing the highest total debt
SELECT i.indicator_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN indicators i ON d.indicator_id = i.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC
LIMIT 1;

-- I6. Find the country with the lowest total debt
SELECT c.country_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
HAVING total_debt > 0
ORDER BY total_debt ASC
LIMIT 1;

-- I7. Calculate total debt for each country and indicator combination
SELECT c.country_name, i.indicator_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries  c ON d.country_id   = c.country_id
JOIN indicators i ON d.indicator_id = i.indicator_id
GROUP BY c.country_name, i.indicator_name
ORDER BY total_debt DESC;

-- I8. Count how many indicators each country has
SELECT c.country_name, COUNT(DISTINCT d.indicator_id) AS indicator_count
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY indicator_count DESC;

-- I9. Display countries whose total debt is above the global average
SELECT c.country_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
HAVING total_debt > (SELECT AVG(sub.country_total)
                     FROM (SELECT SUM(debt_value) AS country_total
                           FROM debt_data
                           GROUP BY country_id) sub)
ORDER BY total_debt DESC;

-- I10. Rank countries based on total debt (highest to lowest)
SELECT
    RANK() OVER (ORDER BY SUM(d.debt_value) DESC) AS debt_rank,
    c.country_name,
    ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY debt_rank;


-- ============================================================
-- 🔹 ADVANCED QUERIES (1–10)
-- ============================================================

-- A1. Find the top 5 indicators contributing most to global debt
SELECT i.indicator_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN indicators i ON d.indicator_id = i.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC
LIMIT 5;

-- A2. Calculate percentage contribution of each country to total global debt
SELECT
    c.country_name,
    ROUND(SUM(d.debt_value), 2) AS total_debt,
    ROUND(SUM(d.debt_value) * 100.0 / (SELECT SUM(debt_value) FROM debt_data), 4) AS pct_contribution
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY pct_contribution DESC;

-- A3. Identify the top 3 countries for each indicator based on debt
SELECT indicator_name, country_name, total_debt, rnk
FROM (
    SELECT
        i.indicator_name,
        c.country_name,
        ROUND(SUM(d.debt_value), 2) AS total_debt,
        RANK() OVER (PARTITION BY i.indicator_name ORDER BY SUM(d.debt_value) DESC) AS rnk
    FROM debt_data d
    JOIN countries  c ON d.country_id   = c.country_id
    JOIN indicators i ON d.indicator_id = i.indicator_id
    GROUP BY i.indicator_name, c.country_name
) ranked
WHERE rnk <= 3
ORDER BY indicator_name, rnk;

-- A4. Find the difference between maximum and minimum debt for each country
SELECT
    c.country_name,
    ROUND(MAX(d.debt_value), 2)                          AS max_debt,
    ROUND(MIN(CASE WHEN d.debt_value > 0 THEN d.debt_value END), 2) AS min_debt,
    ROUND(MAX(d.debt_value) - MIN(CASE WHEN d.debt_value > 0 THEN d.debt_value END), 2) AS debt_range
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY debt_range DESC;

-- A5. Create a view for the top 10 countries with highest debt
CREATE OR REPLACE VIEW top10_countries_view AS
SELECT c.country_name, ROUND(SUM(d.debt_value), 2) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_debt DESC
LIMIT 10;

-- Query the view
SELECT * FROM top10_countries_view;

-- A6. Categorize countries into High / Medium / Low Debt
SELECT
    c.country_name,
    ROUND(SUM(d.debt_value), 2) AS total_debt,
    CASE
        WHEN SUM(d.debt_value) >= 50000000000  THEN 'High Debt'
        WHEN SUM(d.debt_value) >= 10000000000  THEN 'Medium Debt'
        ELSE 'Low Debt'
    END AS debt_category
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- A7. Use window functions to calculate cumulative debt per country
SELECT
    c.country_name,
    ROUND(SUM(d.debt_value), 2) AS total_debt,
    ROUND(SUM(SUM(d.debt_value)) OVER (ORDER BY SUM(d.debt_value) DESC), 2) AS cumulative_debt
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- A8. Find indicators where average debt is higher than the overall average
SELECT i.indicator_name, ROUND(AVG(d.debt_value), 2) AS avg_debt
FROM debt_data d
JOIN indicators i ON d.indicator_id = i.indicator_id
GROUP BY i.indicator_name
HAVING avg_debt > (SELECT AVG(debt_value) FROM debt_data WHERE debt_value > 0)
ORDER BY avg_debt DESC;

-- A9. Identify countries contributing more than 5% of global debt
SELECT
    c.country_name,
    ROUND(SUM(d.debt_value), 2) AS total_debt,
    ROUND(SUM(d.debt_value) * 100.0 / (SELECT SUM(debt_value) FROM debt_data), 2) AS pct
FROM debt_data d
JOIN countries c ON d.country_id = c.country_id
GROUP BY c.country_name
HAVING pct > 5
ORDER BY pct DESC;

-- A10. Find the most dominant indicator (highest contribution) for each country
SELECT country_name, indicator_name, total_debt
FROM (
    SELECT
        c.country_name,
        i.indicator_name,
        ROUND(SUM(d.debt_value), 2) AS total_debt,
        RANK() OVER (PARTITION BY c.country_name ORDER BY SUM(d.debt_value) DESC) AS rnk
    FROM debt_data d
    JOIN countries  c ON d.country_id   = c.country_id
    JOIN indicators i ON d.indicator_id = i.indicator_id
    GROUP BY c.country_name, i.indicator_name
) ranked
WHERE rnk = 1
ORDER BY total_debt DESC;
