# Methodology

## Trade extraction

The extractor resolves EU27 reporter codes from UN Comtrade's public reporter reference file.

For each reporter it makes two annual preview queries:

- imports (`flowCode=M`);
- exports (`flowCode=X`).

Each query requests years 2019–2024, partner World and HS 8542.

The request also narrows customs and transport dimensions where supported.

## Rate limiting

The public API can return HTTP 429.

The extractor:

1. pauses between normal calls;
2. retries 429 responses with increasing backoff;
3. stops with an error if repeated retries fail.

No missing value is replaced with a fabricated number.

## Raw snapshot validation

Returned rows are filtered to:

- requested reporter;
- requested periods;
- requested flow;
- partner World;
- HS 8542.

Exact duplicate records are removed.

If multiple materially different world-aggregate records remain for the same reporter/year/flow, the extractor raises an error rather than choosing or summing them blindly.

## Annual analytical table

Imports and exports are outer-joined by country and year.

Derived fields:

```text
trade_balance_usd = exports_usd - imports_usd
total_reported_trade_usd = exports_usd + imports_usd
export_import_ratio = exports_usd / imports_usd
```

The ratio is blank when imports are zero or missing.

## CAGR

For a country with valid positive values at both endpoints:

```text
CAGR = (value_2024 / value_2019)^(1/5) - 1
```

If either endpoint is missing or non-positive, CAGR is left blank.

## 2024 rankings

Rankings are calculated independently for:

- exports;
- imports;
- trade balance.

Ranks describe only HS 8542 trade among EU27 reporters.

They do not measure overall semiconductor competitiveness.

## Policy context

Policy figures are not used to manufacture a strategy score or forecast.

They are presented alongside trade data as documented policy context.
