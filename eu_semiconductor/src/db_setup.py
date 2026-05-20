"""
db_setup.py
Creates the SQLite database from CSV files and runs analytics queries.
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "data/eu_semiconductor.db"

SCHEMA = """
-- ════════════════════════════════════════════════
-- EU Semiconductor Business Strategy Database
-- ════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS company_financials (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    company             TEXT NOT NULL,
    country             TEXT NOT NULL,
    segment             TEXT NOT NULL,
    year                INTEGER NOT NULL,
    quarter             TEXT NOT NULL,
    revenue_bn_eur      REAL,
    capex_bn_eur        REAL,
    rnd_spend_bn_eur    REAL,
    employees           INTEGER,
    gross_margin_pct    REAL,
    ebitda_margin_pct   REAL
);

CREATE TABLE IF NOT EXISTS market_demand (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    market_segment          TEXT NOT NULL,
    year                    INTEGER NOT NULL,
    eu_market_size_bn_eur   REAL,
    eu_production_share_pct REAL,
    import_dependency_pct   REAL,
    yoy_growth_pct          REAL,
    key_players_count       INTEGER
);

CREATE TABLE IF NOT EXISTS supply_chain (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    material                TEXT NOT NULL,
    primary_source_region   TEXT NOT NULL,
    year                    INTEGER NOT NULL,
    eu_self_sufficiency_pct REAL,
    avg_lead_time_weeks     REAL,
    price_index_2015_100    REAL,
    supply_risk_score       REAL,
    eu_stockpile_months     REAL
);

CREATE TABLE IF NOT EXISTS policy_investments (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    initiative      TEXT NOT NULL,
    country         TEXT NOT NULL,
    budget_bn_eur   REAL,
    year            INTEGER,
    type            TEXT
);

CREATE TABLE IF NOT EXISTS workforce (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    country             TEXT NOT NULL,
    year                INTEGER NOT NULL,
    skill_area          TEXT NOT NULL,
    graduates_annual    INTEGER,
    current_workforce   INTEGER,
    job_vacancy_rate_pct REAL,
    avg_salary_keur     REAL,
    talent_gap_score    REAL
);

CREATE TABLE IF NOT EXISTS competitor_benchmark (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    region                  TEXT NOT NULL,
    year                    INTEGER NOT NULL,
    fab_count               INTEGER,
    leading_edge_pct        REAL,
    mature_node_pct         REAL,
    global_market_share_pct REAL,
    avg_node_nm             REAL,
    govt_subsidy_bn         REAL
);

-- ── Analytical Views ─────────────────────────────────
CREATE VIEW IF NOT EXISTS v_annual_revenue AS
    SELECT company, country, segment, year,
           ROUND(SUM(revenue_bn_eur), 3)     AS total_revenue_bn_eur,
           ROUND(AVG(gross_margin_pct), 1)   AS avg_gross_margin,
           ROUND(AVG(ebitda_margin_pct), 1)  AS avg_ebitda_margin,
           ROUND(SUM(capex_bn_eur), 3)       AS total_capex_bn_eur,
           ROUND(SUM(rnd_spend_bn_eur), 3)   AS total_rnd_bn_eur,
           ROUND(SUM(capex_bn_eur) / NULLIF(SUM(revenue_bn_eur),0) * 100, 1) AS capex_intensity_pct
    FROM company_financials
    GROUP BY company, country, segment, year;

CREATE VIEW IF NOT EXISTS v_supply_risk_summary AS
    SELECT material, primary_source_region,
           ROUND(AVG(supply_risk_score), 2)       AS avg_risk_score,
           ROUND(AVG(eu_self_sufficiency_pct), 1) AS avg_eu_sufficiency_pct,
           ROUND(AVG(avg_lead_time_weeks), 0)      AS avg_lead_weeks,
           ROUND(AVG(eu_stockpile_months), 1)     AS avg_stockpile_months
    FROM supply_chain
    GROUP BY material, primary_source_region
    ORDER BY avg_risk_score DESC;

CREATE VIEW IF NOT EXISTS v_workforce_gaps AS
    SELECT country, skill_area,
           ROUND(AVG(talent_gap_score), 1)       AS avg_gap_score,
           ROUND(AVG(job_vacancy_rate_pct), 1)   AS avg_vacancy_pct,
           ROUND(AVG(avg_salary_keur), 1)        AS avg_salary_keur,
           SUM(graduates_annual)                 AS total_grads_2015_2024
    FROM workforce
    GROUP BY country, skill_area
    ORDER BY avg_gap_score DESC;

CREATE VIEW IF NOT EXISTS v_market_growth AS
    SELECT market_segment,
           MIN(eu_market_size_bn_eur)   AS size_2015,
           MAX(eu_market_size_bn_eur)   AS size_2024,
           ROUND(AVG(yoy_growth_pct), 1) AS avg_growth_pct,
           ROUND(AVG(import_dependency_pct), 1) AS avg_import_dependency,
           ROUND(AVG(eu_production_share_pct), 1) AS avg_eu_share
    FROM market_demand
    GROUP BY market_segment
    ORDER BY avg_growth_pct DESC;
"""

ANALYTICS_QUERIES = {
    "top5_companies_by_revenue_2024": """
        SELECT company, country, segment,
               ROUND(SUM(revenue_bn_eur), 2) AS revenue_bn_eur
        FROM company_financials
        WHERE year = 2024
        GROUP BY company
        ORDER BY revenue_bn_eur DESC
        LIMIT 5
    """,
    "eu_vs_global_market_share": """
        SELECT region, year,
               global_market_share_pct,
               govt_subsidy_bn
        FROM competitor_benchmark
        WHERE year IN (2015, 2019, 2024)
        ORDER BY year, global_market_share_pct DESC
    """,
    "highest_supply_chain_risk": """
        SELECT material, primary_source_region,
               avg_risk_score, avg_eu_sufficiency_pct
        FROM v_supply_risk_summary
        WHERE avg_risk_score > 6
    """,
    "ai_hpc_market_growth": """
        SELECT year, eu_market_size_bn_eur, yoy_growth_pct,
               import_dependency_pct
        FROM market_demand
        WHERE market_segment = 'AI/HPC'
        ORDER BY year
    """,
    "workforce_critical_gaps": """
        SELECT country, skill_area, avg_gap_score, avg_vacancy_pct
        FROM v_workforce_gaps
        WHERE avg_gap_score > 7
        ORDER BY avg_gap_score DESC
        LIMIT 10
    """,
    "total_eu_policy_investment": """
        SELECT type, COUNT(*) AS initiatives,
               ROUND(SUM(budget_bn_eur), 1) AS total_bn_eur
        FROM policy_investments
        GROUP BY type
        ORDER BY total_bn_eur DESC
    """,
    "capex_intensity_leaders": """
        SELECT company, country,
               ROUND(AVG(capex_intensity_pct), 1) AS avg_capex_intensity
        FROM v_annual_revenue
        GROUP BY company
        ORDER BY avg_capex_intensity DESC
        LIMIT 8
    """,
}


def build_database():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Drop and recreate
    for stmt in SCHEMA.split(";"):
        s = stmt.strip()
        if s:
            cur.execute(s)
    conn.commit()

    # Load CSVs
    tables = {
        "company_financials": "data/company_financials.csv",
        "market_demand":      "data/market_demand.csv",
        "supply_chain":       "data/supply_chain.csv",
        "policy_investments": "data/policy_investments.csv",
        "workforce":          "data/workforce.csv",
        "competitor_benchmark":"data/competitor_benchmark.csv",
    }

    for tbl, path in tables.items():
        df = pd.read_csv(path)
        df.to_sql(tbl, conn, if_exists="replace", index=False)
        print(f"  ✓ Loaded {tbl} ({len(df)} rows)")

    conn.commit()

    # Run analytics queries and save results
    os.makedirs("outputs", exist_ok=True)
    print("\nRunning analytics queries...")
    results = {}
    for name, sql in ANALYTICS_QUERIES.items():
        df = pd.read_sql_query(sql, conn)
        df.to_csv(f"outputs/{name}.csv", index=False)
        results[name] = df
        print(f"  ✓ {name}: {len(df)} rows")

    conn.close()
    return results


if __name__ == "__main__":
    print("Building EU Semiconductor SQLite database...")
    build_database()
    print(f"\nDatabase saved to: {DB_PATH}")
