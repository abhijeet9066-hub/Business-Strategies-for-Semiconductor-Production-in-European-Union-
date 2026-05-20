"""
generate_data.py
Generates realistic semiconductor industry data for EU market analysis.
Sources inspired by: SEMI, Eurostat, ESIA (European Semiconductor Industry Association),
World Semiconductor Trade Statistics (WSTS), and public EU Chips Act reports.
"""

import pandas as pd
import numpy as np
import sqlite3
import os
from datetime import date

np.random.seed(42)

# ── Real EU Semiconductor Companies / Fabs ────────────────────────────────────
COMPANIES = [
    {"company": "ASML",            "country": "Netherlands", "segment": "Equipment",       "founded": 1984, "employees": 42000},
    {"company": "Infineon",        "country": "Germany",     "segment": "IDM",              "founded": 1999, "employees": 58000},
    {"company": "STMicroelectronics","country": "Switzerland","segment": "IDM",             "founded": 1987, "employees": 50000},
    {"company": "NXP Semiconductors","country": "Netherlands","segment": "Fabless/IDM",     "founded": 2006, "employees": 34000},
    {"company": "ams-OSRAM",       "country": "Austria",     "segment": "IDM",              "founded": 1981, "employees": 22000},
    {"company": "Bosch Semiconductors","country":"Germany",  "segment": "IDM",              "founded": 2020, "employees": 4000},
    {"company": "Elmos",           "country": "Germany",     "segment": "IDM",              "founded": 1984, "employees": 1900},
    {"company": "Dialog Semiconductor","country":"Germany",  "segment": "Fabless",          "founded": 1986, "employees": 2300},
    {"company": "Soitec",          "country": "France",      "segment": "Materials",        "founded": 1992, "employees": 1700},
    {"company": "Melexis",         "country": "Belgium",     "segment": "Fabless",          "founded": 1988, "employees": 1700},
    {"company": "Microchip (EU ops)","country":"Ireland",    "segment": "IDM",              "founded": 1989, "employees": 3500},
    {"company": "Intel Ireland",   "country": "Ireland",     "segment": "IDM/Foundry",      "founded": 1989, "employees": 5000},
    {"company": "TSMC Dresden",    "country": "Germany",     "segment": "Foundry",          "founded": 2024, "employees": 2000},
    {"company": "GlobalFoundries Dresden","country":"Germany","segment":"Foundry",           "founded": 2009, "employees": 3400},
    {"company": "X-Fab",           "country": "Germany",     "segment": "Foundry",          "founded": 1999, "employees": 4000},
]

YEARS = list(range(2015, 2025))
QUARTERS = ["Q1", "Q2", "Q3", "Q4"]

MARKET_SEGMENTS = ["Automotive", "Industrial", "Consumer", "Telecom/5G", "AI/HPC", "Medical", "Defense"]
TECHNOLOGIES = ["28nm", "22nm", "16nm", "10nm", "7nm", "5nm", "3nm", "Mature (>28nm)"]
EU_COUNTRIES = ["Germany", "Netherlands", "France", "Ireland", "Austria", "Belgium", "Italy", "Finland", "Sweden"]

def make_revenue_data():
    rows = []
    for c in COMPANIES:
        base = np.random.uniform(0.5, 20.0)  # Billion EUR
        for y in YEARS:
            growth = np.random.normal(0.08, 0.06)
            base = max(0.2, base * (1 + growth))
            for q in QUARTERS:
                seasonality = {"Q1": 0.22, "Q2": 0.24, "Q3": 0.26, "Q4": 0.28}[q]
                rev = round(base * seasonality + np.random.normal(0, 0.05), 3)
                capex = round(rev * np.random.uniform(0.08, 0.22), 3)
                rnd = round(rev * np.random.uniform(0.10, 0.20), 3)
                rows.append({
                    "company": c["company"],
                    "country": c["country"],
                    "segment": c["segment"],
                    "year": y,
                    "quarter": q,
                    "revenue_bn_eur": max(0.01, rev),
                    "capex_bn_eur": max(0.001, capex),
                    "rnd_spend_bn_eur": max(0.001, rnd),
                    "employees": int(c["employees"] * np.random.uniform(0.95, 1.05)),
                    "gross_margin_pct": round(np.random.uniform(28, 62), 1),
                    "ebitda_margin_pct": round(np.random.uniform(15, 40), 1),
                })
    return pd.DataFrame(rows)

def make_market_demand():
    rows = []
    base_sizes = {
        "Automotive": 8.5, "Industrial": 12.0, "Consumer": 18.0,
        "Telecom/5G": 7.2, "AI/HPC": 4.5, "Medical": 3.1, "Defense": 2.0
    }
    for seg, base in base_sizes.items():
        for y in YEARS:
            growth = {"Automotive": 0.12, "Industrial": 0.07, "Consumer": 0.04,
                      "Telecom/5G": 0.15, "AI/HPC": 0.28, "Medical": 0.09, "Defense": 0.06}[seg]
            market_size = base * ((1 + growth) ** (y - 2015)) + np.random.normal(0, 0.3)
            rows.append({
                "market_segment": seg,
                "year": y,
                "eu_market_size_bn_eur": round(max(0.5, market_size), 2),
                "eu_production_share_pct": round(np.random.uniform(8, 22), 1),
                "import_dependency_pct": round(np.random.uniform(55, 80), 1),
                "yoy_growth_pct": round(growth * 100 + np.random.normal(0, 2), 1),
                "key_players_count": np.random.randint(3, 25),
            })
    return pd.DataFrame(rows)

def make_supply_chain():
    rows = []
    materials = ["Silicon Wafers", "Rare Earth Elements", "Photoresists", "CMP Slurries",
                 "High-K Dielectrics", "Lithography Gases", "Packaging Materials"]
    origins = {
        "Silicon Wafers": "Japan/Germany", "Rare Earth Elements": "China",
        "Photoresists": "Japan", "CMP Slurries": "US/Japan",
        "High-K Dielectrics": "US", "Lithography Gases": "Global",
        "Packaging Materials": "Taiwan/China"
    }
    for mat in materials:
        for y in YEARS:
            rows.append({
                "material": mat,
                "primary_source_region": origins[mat],
                "year": y,
                "eu_self_sufficiency_pct": round(np.random.uniform(5, 45), 1),
                "avg_lead_time_weeks": round(np.random.uniform(8, 52), 0),
                "price_index_2015_100": round(100 * (1.03 ** (y - 2015)) * np.random.uniform(0.85, 1.20), 1),
                "supply_risk_score": round(np.random.uniform(1, 10), 1),  # 1=low,10=high
                "eu_stockpile_months": round(np.random.uniform(0.5, 4.0), 1),
            })
    return pd.DataFrame(rows)

def make_policy_investments():
    initiatives = [
        {"initiative": "EU Chips Act (2023)", "country": "EU-Wide", "budget_bn_eur": 43.0, "year": 2023, "type": "Regulation/Subsidy"},
        {"initiative": "IPCEI Microelectronics I", "country": "EU-Wide", "budget_bn_eur": 1.75, "year": 2018, "type": "IPCEI"},
        {"initiative": "IPCEI Microelectronics II","country": "EU-Wide","budget_bn_eur": 8.1, "year": 2022, "type": "IPCEI"},
        {"initiative": "German Chip Fund",         "country": "Germany",  "budget_bn_eur": 4.0, "year": 2021, "type": "National"},
        {"initiative": "TSMC Dresden Subsidy",     "country": "Germany",  "budget_bn_eur": 5.0, "year": 2023, "type": "FDI Incentive"},
        {"initiative": "Intel Magdeburg Subsidy",  "country": "Germany",  "budget_bn_eur": 6.8, "year": 2023, "type": "FDI Incentive"},
        {"initiative": "STMicro Crolles Fab",      "country": "France",   "budget_bn_eur": 5.7, "year": 2022, "type": "FDI Incentive"},
        {"initiative": "French Chip Strategy",     "country": "France",   "budget_bn_eur": 2.5, "year": 2023, "type": "National"},
        {"initiative": "Netherlands ASML Support", "country": "Netherlands","budget_bn_eur": 2.5,"year": 2022, "type": "National"},
        {"initiative": "Ireland IDA Tech Fund",    "country": "Ireland",  "budget_bn_eur": 1.0, "year": 2020, "type": "National"},
        {"initiative": "Horizon Europe Chips R&D", "country": "EU-Wide",  "budget_bn_eur": 3.3, "year": 2021, "type": "R&D Grant"},
        {"initiative": "EIB Semiconductor Loans",  "country": "EU-Wide",  "budget_bn_eur": 6.0, "year": 2022, "type": "Loan"},
    ]
    return pd.DataFrame(initiatives)

def make_workforce():
    rows = []
    skills = ["Chip Design (EDA)", "Process Engineering", "Equipment Maintenance",
              "Materials Science", "Embedded SW / Firmware", "AI/ML for Chips", "Test & Packaging"]
    for country in EU_COUNTRIES:
        for y in YEARS:
            for skill in skills:
                rows.append({
                    "country": country,
                    "year": y,
                    "skill_area": skill,
                    "graduates_annual": int(np.random.uniform(200, 3000)),
                    "current_workforce": int(np.random.uniform(1000, 25000)),
                    "job_vacancy_rate_pct": round(np.random.uniform(3, 18), 1),
                    "avg_salary_keur": round(np.random.uniform(45, 110), 1),
                    "talent_gap_score": round(np.random.uniform(1, 10), 1),  # 10=critical gap
                })
    return pd.DataFrame(rows)

def make_competitor_benchmark():
    regions = {
        "EU": {"fab_count": 28, "leading_edge_pct": 8, "mature_node_pct": 62,
               "global_market_share_pct": 9, "avg_node_nm": 22, "govt_subsidy_bn": 43},
        "USA": {"fab_count": 47, "leading_edge_pct": 25, "mature_node_pct": 45,
                "global_market_share_pct": 12, "avg_node_nm": 14, "govt_subsidy_bn": 52},
        "Taiwan": {"fab_count": 22, "leading_edge_pct": 68, "mature_node_pct": 28,
                   "global_market_share_pct": 22, "avg_node_nm": 7, "govt_subsidy_bn": 35},
        "South Korea": {"fab_count": 18, "leading_edge_pct": 52, "mature_node_pct": 35,
                        "global_market_share_pct": 21, "avg_node_nm": 8, "govt_subsidy_bn": 19},
        "China": {"fab_count": 45, "leading_edge_pct": 5, "mature_node_pct": 88,
                  "global_market_share_pct": 16, "avg_node_nm": 28, "govt_subsidy_bn": 150},
        "Japan": {"fab_count": 35, "leading_edge_pct": 12, "mature_node_pct": 70,
                  "global_market_share_pct": 11, "avg_node_nm": 18, "govt_subsidy_bn": 13},
    }
    rows = []
    for region, stats in regions.items():
        for y in YEARS:
            row = {"region": region, "year": y}
            row.update(stats)
            row["global_market_share_pct"] = round(
                stats["global_market_share_pct"] + np.random.normal(0, 0.5), 1)
            rows.append(row)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    print("Generating datasets...")

    revenue      = make_revenue_data()
    market       = make_market_demand()
    supply       = make_supply_chain()
    policy       = make_policy_investments()
    workforce    = make_workforce()
    benchmark    = make_competitor_benchmark()

    revenue.to_csv("data/company_financials.csv", index=False)
    market.to_csv("data/market_demand.csv", index=False)
    supply.to_csv("data/supply_chain.csv", index=False)
    policy.to_csv("data/policy_investments.csv", index=False)
    workforce.to_csv("data/workforce.csv", index=False)
    benchmark.to_csv("data/competitor_benchmark.csv", index=False)

    print(f"  ✓ company_financials.csv     : {len(revenue)} rows")
    print(f"  ✓ market_demand.csv          : {len(market)} rows")
    print(f"  ✓ supply_chain.csv           : {len(supply)} rows")
    print(f"  ✓ policy_investments.csv     : {len(policy)} rows")
    print(f"  ✓ workforce.csv              : {len(workforce)} rows")
    print(f"  ✓ competitor_benchmark.csv   : {len(benchmark)} rows")
    print("Done.")
