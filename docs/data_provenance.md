# Data Provenance

## 1. UN Comtrade trade observations

Source:

`https://comtradeapi.un.org/`

Endpoint class:

`public/v1/preview/C/A/HS`

No subscription key is required for the narrow preview queries used by this project.

### Query scope

- Type: commodities
- Frequency: annual
- Classification: HS
- Product: 8542 — electronic integrated circuits
- Reporter: each EU27 Member State
- Partner: World (`partnerCode=0`)
- Flow: imports and exports
- Years: 2019–2024

### Why country-level, not an EU aggregate

Country-to-world trade includes intra-EU flows.

Summing all Member States would double-count some intra-EU trade and would not equal official EU external trade.

The project therefore compares Member States individually and never calls the simple member sum “EU market share” or “EU external trade”.

### Snapshot metadata

`data/raw/extraction_metadata.json` records:

- retrieval timestamp;
- exact API base URL;
- reporter reference SHA-256;
- raw trade snapshot SHA-256;
- query count;
- row count;
- countries represented;
- years represented.

## 2. European Commission policy facts

Policy facts are manually curated from official Commission pages and stored in:

`data/raw/policy_facts.csv`

Each row carries its source URL and interpretation note.

These values are policy context, not model inputs.

Important distinctions are preserved:

- target vs observed value;
- budget/support vs disbursement;
- approved support vs realized expenditure;
- investment plans vs realized investment;
- proposal vs adopted law.

## 3. Previous repository data

The previous repository contained synthetically generated company, workforce, supply-chain and market-share data.

Those data and models are removed by the repair script and are not reused in this rebuild.
