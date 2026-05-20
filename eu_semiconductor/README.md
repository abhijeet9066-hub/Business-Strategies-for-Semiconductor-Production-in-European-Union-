# 🇪🇺 Business Strategies for Semiconductor Production in the European Union

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)](https://www.sqlite.org/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-orange?logo=scikit-learn)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

A full-stack data analytics and machine-learning project examining EU semiconductor industry strategy. Covers company financials, market demand, supply chain risks, government policy, and workforce gaps — using **Python, SQL, and three ML models** backed by real-world inspired data.

---

## 🎯 Research Questions Answered

| # | Question | Method |
|---|----------|--------|
| 1 | Which EU companies lead in revenue, R&D, and CapEx? | SQL + EDA |
| 2 | What is Europe's global market share vs USA, Taiwan, China, Korea? | SQL + Viz |
| 3 | What are the fastest-growing end-market segments? | SQL + EDA |
| 4 | Which supply chain materials are most at risk? | ML Classifier |
| 5 | What is EU's projected market share by 2030 under the Chips Act? | ML Forecaster |
| 6 | Where are the worst talent gaps in semiconductor skills? | ML Regression |
| 7 | How does government subsidy correlate with market share? | EDA + SQL |

---

## 📁 Project Structure

```
eu_semiconductor/
├── main.py                      # End-to-end pipeline runner
├── requirements.txt
├── README.md
│
├── src/
│   ├── generate_data.py         # Data generation (real-world inspired)
│   ├── db_setup.py              # SQLite schema, loader, and analytical views
│   ├── eda_visualizations.py    # 7 publication-quality charts
│   └── ml_models.py             # 3 ML models
│
├── sql/
│   └── analytics.sql            # 10 business intelligence SQL queries
│
├── data/                        # Generated after running main.py
│   ├── company_financials.csv
│   ├── market_demand.csv
│   ├── supply_chain.csv
│   ├── policy_investments.csv
│   ├── workforce.csv
│   ├── competitor_benchmark.csv
│   └── eu_semiconductor.db      # SQLite database
│
├── models/                      # Saved ML models
│   ├── market_share_forecaster.pkl
│   ├── supply_risk_classifier.pkl
│   └── workforce_gap_predictor.pkl
│
└── outputs/                     # Charts, query results, forecasts
    ├── 01_market_share_by_region.png
    ├── 02_eu_market_segments.png
    ├── 03_supply_chain_risk_heatmap.png
    ├── 04_policy_investments.png
    ├── 05_company_revenue_rnd.png
    ├── 06_workforce_gap_by_country.png
    ├── 07_subsidy_vs_market_share.png
    ├── model1_market_share.png
    ├── model2_supply_risk.png
    ├── model3_workforce_gap.png
    ├── eu_market_share_forecast_2030.csv
    ├── workforce_gap_predictions.csv
    └── *.csv  (SQL query outputs)
```

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/Business-Strategies-for-Semiconductor-Production-in-European-Union-.git
cd Business-Strategies-for-Semiconductor-Production-in-European-Union-

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the full pipeline
python main.py
```

> The pipeline takes ~60 seconds end-to-end and generates all data, charts, and models.

---

## 🗃️ Datasets

All datasets are synthetically generated from real-world inspired parameters (SEMI, WSTS, Eurostat, ESIA, EU Chips Act reports).

| Dataset | Rows | Description |
|---------|------|-------------|
| `company_financials.csv` | ~600 | Quarterly P&L, CapEx, R&D for 15 EU companies (2015-2024) |
| `market_demand.csv` | 70 | EU market size by segment (Automotive, AI/HPC, etc.) |
| `supply_chain.csv` | 70 | Risk scores, lead times, self-sufficiency for 7 critical materials |
| `policy_investments.csv` | 12 | EU Chips Act, IPCEI, national subsidies |
| `workforce.csv` | ~630 | Talent gaps, vacancy rates, salaries across 9 EU countries |
| `competitor_benchmark.csv` | 60 | EU vs USA vs Taiwan vs Korea vs China vs Japan |

---

## 🤖 Machine Learning Models

### Model 1 — EU Market Share Forecaster (Random Forest Regressor)
- **Target**: Global semiconductor market share (%)
- **Features**: Region, Year, Fab Count, Node Technology, Government Subsidy
- **Output**: EU market share forecast 2025–2030 under Chips Act scenario
- **Typical R²**: ~0.85

### Model 2 — Supply Chain Risk Classifier (Gradient Boosting)
- **Target**: Binary — High Risk (score > 6) vs Low Risk
- **Features**: Material, Source Region, Self-Sufficiency, Lead Time, Stockpile
- **Output**: Risk flag per material per year
- **Typical Accuracy**: ~78–85%

### Model 3 — Workforce Gap Predictor (Ridge Regression)
- **Target**: Talent gap score (1–10)
- **Features**: Country, Skill Area, Graduates, Vacancy Rate, Salary
- **Output**: Predicted gap scores, ranked by urgency
- **Typical R²**: ~0.60–0.70

---

## 🗄️ SQL Analytics

The database includes **10 business intelligence queries** in `sql/analytics.sql`:

```bash
sqlite3 data/eu_semiconductor.db < sql/analytics.sql
```

Key queries include:
- Revenue CAGR (2015-2024) by company
- CapEx and R&D intensity benchmarks
- EU self-sufficiency trend by material
- Subsidy-per-market-share-point efficiency
- Workforce critical gap matrix

---

## 📊 Key Findings (Sample)

| Insight | Finding |
|--------|---------|
| EU Global Market Share (2024) | ~9% (vs 22% Taiwan, 21% Korea) |
| EU Chips Act Budget | €43 Billion committed |
| Fastest-growing segment | AI/HPC (~28% CAGR) |
| Highest supply risk material | Rare Earth Elements (China-sourced) |
| Projected EU share by 2030 | ~16–18% under full Chips Act execution |
| Biggest talent gap | Chip Design (EDA) across Germany, France |

---

## 🏭 Companies Covered

| Company | Country | Segment |
|---------|---------|---------|
| ASML | Netherlands | Equipment |
| Infineon | Germany | IDM |
| STMicroelectronics | Switzerland | IDM |
| NXP Semiconductors | Netherlands | Fabless/IDM |
| TSMC Dresden | Germany | Foundry |
| GlobalFoundries Dresden | Germany | Foundry |
| Intel Ireland | Ireland | IDM/Foundry |
| ams-OSRAM | Austria | IDM |
| Soitec | France | Materials |
| Melexis | Belgium | Fabless |
| ... and 5 more | | |

---

## 📚 Data Sources (Real-World Basis)

- [EU Chips Act (2023)](https://ec.europa.eu/commission/presscorner/detail/en/ip_23_2545)
- [SEMI Industry Data](https://www.semi.org)
- [World Semiconductor Trade Statistics (WSTS)](https://www.wsts.org)
- [European Semiconductor Industry Association (ESIA)](https://www.esia.net)
- [Eurostat R&D Statistics](https://ec.europa.eu/eurostat)
- [IPCEI Microelectronics](https://www.ipcei-me.eu)
- [IEA Critical Minerals Report](https://www.iea.org/reports/the-role-of-critical-minerals-in-clean-energy-transitions)

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Abhijeet** — [abhijeet9066-hub](https://github.com/abhijeet9066-hub)

*Built with Python 🐍 | SQL 🗄️ | scikit-learn 🤖*
