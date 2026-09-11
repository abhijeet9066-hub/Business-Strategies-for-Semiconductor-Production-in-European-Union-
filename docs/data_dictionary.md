# Data Dictionary

## `member_state_trade_year.csv`

| Field | Meaning |
|---|---|
| iso3 | EU Member State ISO3 code |
| country | Reporter name resolved from UN Comtrade reference data |
| year | Calendar year |
| exports_usd | Reported HS 8542 exports to World |
| imports_usd | Reported HS 8542 imports from World |
| trade_balance_usd | exports minus imports |
| total_reported_trade_usd | exports plus imports |
| export_import_ratio | exports divided by imports |

## `country_strategy_summary.csv`

| Field | Meaning |
|---|---|
| iso3 | Member State |
| country | Reporter name |
| first_year | Earliest observed project year |
| last_year | Latest observed project year |
| exports_2019_usd | 2019 export value if available |
| exports_2024_usd | 2024 export value if available |
| imports_2019_usd | 2019 import value if available |
| imports_2024_usd | 2024 import value if available |
| export_cagr_2019_2024 | CAGR when endpoints are valid |
| import_cagr_2019_2024 | CAGR when endpoints are valid |
| trade_balance_2024_usd | 2024 exports minus imports |
| export_rank_2024 | Rank among EU27 reporters |
| import_rank_2024 | Rank among EU27 reporters |
| trade_balance_rank_2024 | Rank among EU27 reporters |

## `policy_facts.csv`

Policy statements copied from official European Commission sources.

The `interpretation` field distinguishes targets, plans, approved support, budget amounts and preliminary estimates.
