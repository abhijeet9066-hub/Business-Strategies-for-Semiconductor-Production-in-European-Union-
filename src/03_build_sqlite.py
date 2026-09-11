from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "eu_semiconductor_strategy.sqlite"

TABLES = {
    "member_state_trade_year": "member_state_trade_year.csv",
    "country_strategy_summary": "country_strategy_summary.csv",
    "eu27_2024_rankings": "eu27_2024_rankings.csv",
    "trade_data_quality": "trade_data_quality.csv",
    "policy_facts": "policy_facts.csv",
}


def main():
    for filename in TABLES.values():
        path = PROCESSED / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}. Run prior pipeline steps first.")

    conn = sqlite3.connect(DB)
    try:
        counts = {}
        for table, filename in TABLES.items():
            df = pd.read_csv(PROCESSED / filename)
            df.to_sql(table, conn, if_exists="replace", index=False)
            counts[table] = len(df)

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_trade_iso_year "
            "ON member_state_trade_year(iso3, year)"
        )
        conn.commit()
    finally:
        conn.close()

    print(f"SQLite database: {DB}")
    for table, count in counts.items():
        print(f"{table} rows: {count:,}")


if __name__ == "__main__":
    main()
