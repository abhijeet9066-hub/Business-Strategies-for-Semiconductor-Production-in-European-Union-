# Power BI Dashboard Blueprint

## Page 1 — EU27 Semiconductor Trade Overview

Cards:

- countries represented
- selected country's 2024 HS8542 exports
- selected country's 2024 HS8542 imports
- selected country's trade balance
- export/import ratio

Mandatory note:

> Member-State world trade includes intra-EU trade. Do not interpret a simple Member-State sum as EU external trade or EU global market share.

## Page 2 — Export Leadership

Bar chart:

- 2024 exports by Member State
- export rank

Optional tooltip:

- 2019 exports
- export CAGR
- trade balance

## Page 3 — Import Exposure & Balance

Charts:

- 2024 imports
- trade balance
- export/import ratio

Do not label the ratio “self-sufficiency.”

## Page 4 — 2019–2024 Country Trends

Line charts for:

- exports
- imports
- trade balance

Country slicer.

## Page 5 — Growth & Ranking Matrix

Matrix:

- export rank
- import rank
- balance rank
- export CAGR
- import CAGR

## Page 6 — Chips Act Policy Context

Cards/table from `policy_facts.csv`.

Use the interpretation field prominently so:

- targets are not shown as actual outcomes;
- plans are not shown as realized investment;
- approved support is not shown as cash already spent;
- Chips Act 2.0 remains labeled a proposal.

## Page 7 — Provenance & Limitations

Show:

- UN Comtrade source
- HS 8542 definition
- 2019–2024 fixed window
- snapshot SHA-256
- country-level world-trade caveat
- policy-source URLs
- previous synthetic-data workflow removed
