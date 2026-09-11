# EU Semiconductor Strategy Analytics

A reproducible **UN Comtrade + European Commission + Python + SQL + Power BI** flagship portfolio project for analysing the European Union semiconductor landscape using real public data.

> **Scope warning:** Trade analytics use HS `8542` — electronic integrated circuits — reported by individual EU Member States to UN Comtrade. Country-reported world trade includes intra-EU trade. Member-state values must therefore **not** be summed and presented as EU external trade or EU global market share.

## Why This Repository Was Rebuilt

The previous version was visually polished but all core datasets were synthetically generated from “real-world inspired” assumptions, and the three machine-learning models were trained on those generated values.

That made outputs such as 2030 EU market-share forecasts, supply-risk classifications, workforce-gap predictions and company financial trends unsuitable as factual portfolio claims.

This rebuild removes those synthetic market datasets and replaces them with:

- real UN Comtrade annual trade observations for HS 8542;
- all 27 EU Member States;
- a fixed historical window from 2019 through 2024;
- official European Commission policy facts;
- transparent source metadata and SHA-256 hashes;
- reproducible SQL and Power BI analytical layers.

## Trade Dataset

The live extractor queries the no-key UN Comtrade preview API.

Dimensions:

```text
Reporter: all EU27 Member States
Commodity: HS 8542 — Electronic integrated circuits
Partner: World
Flow: Imports and Exports
Frequency: Annual
Years: 2019–2024
```

The extractor deliberately fixes the historical end year at **2024** rather than implying that partial or unavailable 2025/2026 annual data are complete.

## API Reliability

The UN Comtrade preview API is rate limited.

The extractor therefore:

- makes narrow queries;
- pauses between requests;
- retries HTTP 429 responses with backoff;
- records exact request URLs and retrieval timestamps;
- stores the raw JSON snapshot;
- records SHA-256 hashes;
- fails rather than silently fabricating data.

CI never calls the live API. GitHub Actions rebuilds analytics from the committed snapshot.

## What We Measure

For each Member State and year:

- HS 8542 imports from the world;
- HS 8542 exports to the world;
- trade balance;
- total reported trade;
- export/import ratio.

Country summaries also calculate:

- first and latest observed year;
- 2019–2024 export CAGR when endpoints are available;
- 2019–2024 import CAGR when endpoints are available;
- 2024 export rank among EU27 reporters;
- 2024 import rank among EU27 reporters;
- 2024 trade-balance rank.

These are **trade indicators**, not measures of semiconductor production capacity, fab output, technological leadership or self-sufficiency.

## Policy Context

`data/raw/policy_facts.csv` contains a small curated snapshot of official European Commission policy statements, including:

- the original Chips Act target of 20% global market share by 2030;
- more than €43 billion of policy-driven investment supporting the original Chips Act;
- up to €3.3 billion in EU budget support for the Chips for Europe Initiative;
- Commission reporting that the Chips Act had triggered more than €80 billion in public/private investment plans;
- €8.1 billion in IPCEI public support and €13.7 billion expected private investment;
- the 3 June 2026 Chips Act 2.0 proposal;
- the Commission's 2026 preliminary €20–40 billion investment estimate for an advanced-chips initiative.

Policy figures are retained with their original wording context. **Planned, expected, approved and budgeted amounts are not treated as realized investment.**

## Outputs

```text
data/raw/
  comtrade_reporters_reference.json
  comtrade_preview_snapshot.json
  extraction_metadata.json
  policy_facts.csv

data/processed/
  member_state_trade_year.csv
  country_strategy_summary.csv
  eu27_2024_rankings.csv
  trade_data_quality.csv
  policy_facts.csv
  eu_semiconductor_strategy.sqlite

data/powerbi/
  member_state_trade_year.csv
  country_strategy_summary.csv
  eu27_2024_rankings.csv
  policy_facts.csv
```

## Pipeline

```text
UN Comtrade public preview API
        ↓
src/01_extract_comtrade.py
        ↓
raw API snapshot + provenance
        ↓
src/02_build_strategy_analytics.py
        ↓
trade analytics and rankings
        ↓
src/03_build_sqlite.py
        ↓
SQLite analytical warehouse
        ↓
src/04_export_powerbi.py
        ↓
Power BI-ready tables
```

## Run

```bash
python -m pip install -r requirements.txt
python src/01_extract_comtrade.py
python src/02_build_strategy_analytics.py
python src/03_build_sqlite.py
python src/04_export_powerbi.py
python src/validate_repo.py
```

The extraction step makes roughly two API calls per EU Member State and can take around one minute because the script respects public API rate limits.

## SQL Questions

The warehouse supports questions such as:

- Which EU Member States report the highest HS 8542 exports?
- Which countries have the largest integrated-circuit trade surpluses or deficits?
- Which Member States show the strongest 2019–2024 export growth?
- How did Germany, the Netherlands, Ireland, France and Italy change over time?
- Which countries have the highest export/import ratio?
- What are the official Chips Act policy targets and investment statements?

## Power BI Pages

1. EU27 Semiconductor Trade Overview
2. Member-State Export Leadership
3. Import Exposure & Trade Balance
4. 2019–2024 Country Trends
5. Growth & Ranking Matrix
6. Chips Act Policy Context
7. Data Provenance & Limitations

## Interview Summary

> I replaced a synthetic semiconductor strategy project with a reproducible public-data workflow. I query UN Comtrade for HS 8542 integrated-circuit trade for all 27 EU Member States from 2019 to 2024, enforce rate limiting and retry logic, preserve raw API snapshots and SHA-256 provenance, calculate country-level trade balances, growth rates and rankings, and combine those data with clearly labeled European Commission Chips Act policy facts. I intentionally avoid turning member-state trade into a false EU market-share estimate and do not train forecasting models on invented market assumptions.

## Skills Demonstrated

- international trade analytics
- UN Comtrade API integration
- EU industrial-policy research
- semiconductor strategy analysis
- rate-limit-safe API engineering
- data provenance and hashing
- CAGR and ranking analysis
- SQLite / SQL
- Power BI modeling
- responsible interpretation of economic data
- GitHub Actions CI

## Author

**Abhijeet Vasantrao Patil**  
GitHub: https://github.com/abhijeet9066-hub
