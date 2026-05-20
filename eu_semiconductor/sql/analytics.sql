-- ════════════════════════════════════════════════════════════════
-- EU Semiconductor Business Strategy — SQL Analytics Queries
-- Database: data/eu_semiconductor.db  (SQLite)
-- Run: sqlite3 data/eu_semiconductor.db < sql/analytics.sql
-- ════════════════════════════════════════════════════════════════

.headers on
.mode column
.width 30 15 15 15 15

-- ── Q1. Top EU Companies by 2024 Revenue ─────────────────────────────────────
SELECT '=== Q1: Top EU Companies by 2024 Revenue ===' AS "";
SELECT company, country, segment,
       ROUND(SUM(revenue_bn_eur), 2)   AS revenue_2024_bn_eur,
       ROUND(AVG(gross_margin_pct), 1) AS avg_gross_margin_pct
FROM company_financials
WHERE year = 2024
GROUP BY company
ORDER BY revenue_2024_bn_eur DESC
LIMIT 10;

-- ── Q2. EU Market Share vs Rivals (Latest Year) ──────────────────────────────
SELECT '=== Q2: EU Market Share vs Rivals (2024) ===' AS "";
SELECT region,
       ROUND(AVG(global_market_share_pct), 1) AS market_share_pct,
       ROUND(AVG(govt_subsidy_bn), 1)          AS govt_subsidy_bn_eur,
       ROUND(AVG(leading_edge_pct), 1)         AS leading_edge_share_pct,
       ROUND(AVG(avg_node_nm), 1)              AS avg_node_nm
FROM competitor_benchmark
WHERE year = 2024
ORDER BY market_share_pct DESC;

-- ── Q3. Fastest-Growing Market Segments ──────────────────────────────────────
SELECT '=== Q3: Market Segment Growth Analysis ===' AS "";
SELECT market_segment,
       ROUND(AVG(yoy_growth_pct), 1)          AS avg_growth_pct,
       ROUND(MIN(eu_market_size_bn_eur), 2)   AS size_2015_bn_eur,
       ROUND(MAX(eu_market_size_bn_eur), 2)   AS size_2024_bn_eur,
       ROUND(AVG(import_dependency_pct), 1)   AS avg_import_dependency_pct
FROM market_demand
GROUP BY market_segment
ORDER BY avg_growth_pct DESC;

-- ── Q4. Critical Supply Chain Vulnerabilities ─────────────────────────────────
SELECT '=== Q4: Critical Supply Chain Risks (avg risk > 5) ===' AS "";
SELECT material, primary_source_region,
       ROUND(AVG(supply_risk_score), 2)       AS avg_risk_score,
       ROUND(AVG(eu_self_sufficiency_pct), 1) AS eu_sufficiency_pct,
       ROUND(AVG(avg_lead_time_weeks), 0)     AS avg_lead_weeks,
       ROUND(AVG(eu_stockpile_months), 1)     AS stockpile_months
FROM supply_chain
GROUP BY material, primary_source_region
HAVING avg_risk_score > 5
ORDER BY avg_risk_score DESC;

-- ── Q5. Policy Investment ROI Proxy (subsidy per market share point) ──────────
SELECT '=== Q5: Policy Investment vs Market Share Impact ===' AS "";
SELECT cb.region,
       ROUND(AVG(cb.govt_subsidy_bn), 1)           AS avg_subsidy_bn_eur,
       ROUND(AVG(cb.global_market_share_pct), 1)   AS avg_market_share_pct,
       ROUND(AVG(cb.govt_subsidy_bn) /
             NULLIF(AVG(cb.global_market_share_pct), 0), 2) AS subsidy_per_share_pt
FROM competitor_benchmark cb
GROUP BY cb.region
ORDER BY avg_market_share_pct DESC;

-- ── Q6. Workforce Talent Gap Leaders ─────────────────────────────────────────
SELECT '=== Q6: Worst Workforce Gaps (2024) ===' AS "";
SELECT country, skill_area,
       ROUND(AVG(talent_gap_score), 1)       AS avg_gap_score,
       ROUND(AVG(job_vacancy_rate_pct), 1)   AS vacancy_rate_pct,
       ROUND(AVG(avg_salary_keur), 0)        AS avg_salary_keur,
       SUM(graduates_annual)                 AS total_annual_graduates
FROM workforce
WHERE year = 2024
GROUP BY country, skill_area
HAVING avg_gap_score > 7
ORDER BY avg_gap_score DESC
LIMIT 12;

-- ── Q7. R&D Intensity Leaders ─────────────────────────────────────────────────
SELECT '=== Q7: R&D Intensity by Company ===' AS "";
SELECT company, country,
       ROUND(SUM(rnd_spend_bn_eur), 2)                               AS total_rnd_bn_eur,
       ROUND(SUM(rnd_spend_bn_eur)/NULLIF(SUM(revenue_bn_eur),0)*100,1) AS rnd_intensity_pct
FROM company_financials
GROUP BY company
ORDER BY rnd_intensity_pct DESC
LIMIT 10;

-- ── Q8. Year-over-Year Revenue CAGR per Segment ──────────────────────────────
SELECT '=== Q8: Revenue CAGR by Company (2015-2024) ===' AS "";
WITH base AS (
    SELECT company, year, SUM(revenue_bn_eur) AS rev
    FROM company_financials
    WHERE year IN (2015, 2024)
    GROUP BY company, year
),
spread AS (
    SELECT company,
           MAX(CASE WHEN year=2015 THEN rev END) AS rev_2015,
           MAX(CASE WHEN year=2024 THEN rev END) AS rev_2024
    FROM base GROUP BY company
)
SELECT company,
       ROUND(rev_2015, 2) AS rev_2015_bn,
       ROUND(rev_2024, 2) AS rev_2024_bn,
       ROUND((POWER(rev_2024 / NULLIF(rev_2015,0), 1.0/9) - 1) * 100, 1) AS cagr_pct
FROM spread
ORDER BY cagr_pct DESC;

-- ── Q9. CapEx Intensity (Investment-Readiness Signal) ────────────────────────
SELECT '=== Q9: CapEx Intensity Leaders ===' AS "";
SELECT company, country,
       ROUND(SUM(capex_bn_eur), 2)                                AS total_capex_bn_eur,
       ROUND(SUM(capex_bn_eur)/NULLIF(SUM(revenue_bn_eur),0)*100, 1) AS capex_intensity_pct
FROM company_financials
GROUP BY company
ORDER BY capex_intensity_pct DESC
LIMIT 10;

-- ── Q10. EU Self-Sufficiency Trend (Materials) ────────────────────────────────
SELECT '=== Q10: EU Materials Self-Sufficiency Trend ===' AS "";
SELECT material,
       ROUND(AVG(CASE WHEN year <= 2018 THEN eu_self_sufficiency_pct END), 1) AS sufficiency_2015_18,
       ROUND(AVG(CASE WHEN year >= 2021 THEN eu_self_sufficiency_pct END), 1) AS sufficiency_2021_24,
       ROUND(AVG(CASE WHEN year >= 2021 THEN eu_self_sufficiency_pct END) -
             AVG(CASE WHEN year <= 2018 THEN eu_self_sufficiency_pct END), 1) AS improvement
FROM supply_chain
GROUP BY material
ORDER BY improvement DESC;
