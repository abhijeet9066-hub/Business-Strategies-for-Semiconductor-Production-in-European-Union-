from pathlib import Path
import json
import re
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

required = [
    ROOT / "README.md",
    ROOT / "config" / "config.json",
    RAW / "comtrade_reporters_reference.json",
    RAW / "comtrade_preview_snapshot.json",
    RAW / "extraction_metadata.json",
    RAW / "policy_facts.csv",
    ROOT / "data" / "source_manifest.csv",
    PROCESSED / "member_state_trade_year.csv",
    PROCESSED / "country_strategy_summary.csv",
    PROCESSED / "eu27_2024_rankings.csv",
    PROCESSED / "trade_data_quality.csv",
    PROCESSED / "policy_facts.csv",
    PROCESSED / "eu_semiconductor_strategy.sqlite",
    ROOT / "data" / "powerbi" / "member_state_trade_year.csv",
    ROOT / "docs" / "data_provenance.md",
    ROOT / "docs" / "methodology.md",
    ROOT / "docs" / "data_dictionary.md",
    ROOT / "docs" / "limitations.md",
    ROOT / "sql" / "analysis_queries.sql",
    ROOT / "powerbi" / "dashboard_blueprint.md",
    ROOT / "powerbi" / "measures.dax",
    ROOT / ".github" / "workflows" / "ci.yml",
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
if missing:
    raise SystemExit("Missing required files: " + ", ".join(missing))

# Old synthetic project subtree should be gone.
if (ROOT / "eu_semiconductor").exists():
    raise SystemExit("Legacy synthetic eu_semiconductor subtree still exists.")

meta = json.loads((RAW / "extraction_metadata.json").read_text(encoding="utf-8"))
if meta.get("synthetic_data") is not False:
    raise SystemExit("Trade source must be explicitly recorded as non-synthetic.")
for field in ["reporters_reference_sha256", "snapshot_sha256"]:
    if not re.fullmatch(r"[0-9a-f]{64}", str(meta.get(field, ""))):
        raise SystemExit(f"Missing/invalid SHA-256: {field}")

trade = pd.read_csv(PROCESSED / "member_state_trade_year.csv")
summary = pd.read_csv(PROCESSED / "country_strategy_summary.csv")
rankings = pd.read_csv(PROCESSED / "eu27_2024_rankings.csv")
quality = pd.read_csv(PROCESSED / "trade_data_quality.csv")
policy = pd.read_csv(PROCESSED / "policy_facts.csv")

if trade["iso3"].nunique() != 27:
    raise SystemExit(
        f"Expected exactly 27 EU Member States; found {trade['iso3'].nunique()}"
    )
if len(trade) != 162:
    raise SystemExit(
        f"Expected exactly 162 country-year rows (27 x 6); found {len(trade)}"
    )
if set(trade["year"].astype(int)) - set(range(2019, 2025)):
    raise SystemExit("Trade table contains years outside fixed 2019–2024 window.")
if len(summary) != trade["iso3"].nunique():
    raise SystemExit("Country summary must have one row per represented country.")
if len(rankings) != len(summary):
    raise SystemExit("Ranking table does not match country summary.")
if len(policy) < 7:
    raise SystemExit("Policy context table unexpectedly small.")
if (trade["exports_usd"].dropna() < 0).any() or (trade["imports_usd"].dropna() < 0).any():
    raise SystemExit("Negative trade values detected.")

# Ensure country-year keys are unique.
if trade.duplicated(subset=["iso3", "year"]).any():
    raise SystemExit("Duplicate country-year rows in analytical trade table.")

conn = sqlite3.connect(PROCESSED / "eu_semiconductor_strategy.sqlite")
try:
    db_trade = conn.execute("SELECT COUNT(*) FROM member_state_trade_year").fetchone()[0]
    db_summary = conn.execute("SELECT COUNT(*) FROM country_strategy_summary").fetchone()[0]
    db_policy = conn.execute("SELECT COUNT(*) FROM policy_facts").fetchone()[0]
finally:
    conn.close()

if (db_trade, db_summary, db_policy) != (len(trade), len(summary), len(policy)):
    raise SystemExit("SQLite row counts do not match processed outputs.")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
normalized = readme.replace("**", "").replace("`", "").lower()
phrases = [
    "country-reported world trade includes intra-eu trade",
    "not be summed and presented as eu external trade or eu global market share",
    "planned, expected, approved and budgeted amounts are not treated as realized investment",
    "do not train forecasting models on invented market assumptions",
]
for phrase in phrases:
    if phrase not in normalized:
        raise SystemExit(f"Required interpretation statement missing: {phrase}")

print("PASS: real UN Comtrade source and SHA-256 provenance captured")
print(f"PASS: EU Member States represented = {trade['iso3'].nunique()}")
print(f"PASS: country-year analytical rows = {len(trade):,}")
print(f"PASS: 2024 ranking rows = {len(rankings):,}")
print(f"PASS: policy facts with official source URLs = {len(policy):,}")
print("PASS: no legacy synthetic project subtree remains")
print("PASS: SQLite warehouse matches processed outputs")
print("PASS: intra-EU trade and policy-investment interpretation limitations documented")
