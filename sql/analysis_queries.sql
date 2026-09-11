-- EU Semiconductor Strategy Analytics
-- HS 8542 = electronic integrated circuits.
-- Member-state world trade includes intra-EU flows; do not sum as EU external trade.

-- 1. Highest 2024 HS8542 exporters among EU27 reporters
SELECT
    country,
    iso3,
    ROUND(exports_2024_usd / 1000000000.0, 2) AS exports_2024_bn_usd,
    export_rank_2024
FROM country_strategy_summary
WHERE exports_2024_usd IS NOT NULL
ORDER BY export_rank_2024
LIMIT 15;

-- 2. Highest 2024 HS8542 importers
SELECT
    country,
    iso3,
    ROUND(imports_2024_usd / 1000000000.0, 2) AS imports_2024_bn_usd,
    import_rank_2024
FROM country_strategy_summary
WHERE imports_2024_usd IS NOT NULL
ORDER BY import_rank_2024
LIMIT 15;

-- 3. 2024 trade balance
SELECT
    country,
    ROUND(trade_balance_2024_usd / 1000000000.0, 2) AS trade_balance_2024_bn_usd,
    trade_balance_rank_2024
FROM country_strategy_summary
WHERE trade_balance_2024_usd IS NOT NULL
ORDER BY trade_balance_rank_2024;

-- 4. Strongest 2019-2024 export CAGR
SELECT
    country,
    ROUND(100.0 * export_cagr_2019_2024, 2) AS export_cagr_pct,
    ROUND(exports_2024_usd / 1000000000.0, 2) AS exports_2024_bn_usd
FROM country_strategy_summary
WHERE export_cagr_2019_2024 IS NOT NULL
ORDER BY export_cagr_2019_2024 DESC;

-- 5. Major EU semiconductor-country trends
SELECT
    country,
    year,
    ROUND(exports_usd / 1000000000.0, 2) AS exports_bn_usd,
    ROUND(imports_usd / 1000000000.0, 2) AS imports_bn_usd,
    ROUND(trade_balance_usd / 1000000000.0, 2) AS balance_bn_usd
FROM member_state_trade_year
WHERE iso3 IN ('DEU','NLD','IRL','FRA','ITA')
ORDER BY country, year;

-- 6. Chips Act policy context
SELECT
    metric,
    value,
    unit,
    reference_date,
    interpretation
FROM policy_facts;
