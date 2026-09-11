from __future__ import annotations

from pathlib import Path
import json
import math
import shutil
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

SNAPSHOT = RAW / "comtrade_preview_snapshot.json"
POLICY = RAW / "policy_facts.csv"


def cagr(start, end, years):
    if pd.isna(start) or pd.isna(end) or start <= 0 or end <= 0 or years <= 0:
        return float("nan")
    return (end / start) ** (1.0 / years) - 1.0


def main():
    if not SNAPSHOT.exists():
        raise FileNotFoundError("Run src/01_extract_comtrade.py first.")
    if not POLICY.exists():
        raise FileNotFoundError("Missing data/raw/policy_facts.csv.")

    payload = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("Trade snapshot contains no retained observations.")

    df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)
    df["primary_value_usd"] = pd.to_numeric(df["primary_value_usd"], errors="raise")

    wide = (
        df.pivot_table(
            index=["iso3", "country", "year"],
            columns="flow_code",
            values="primary_value_usd",
            aggfunc="first",
        )
        .reset_index()
        .rename(columns={"X": "exports_usd", "M": "imports_usd"})
    )

    if "exports_usd" not in wide:
        wide["exports_usd"] = pd.NA
    if "imports_usd" not in wide:
        wide["imports_usd"] = pd.NA

    wide["trade_balance_usd"] = wide["exports_usd"] - wide["imports_usd"]
    wide["total_reported_trade_usd"] = wide["exports_usd"] + wide["imports_usd"]
    wide["export_import_ratio"] = wide["exports_usd"] / wide["imports_usd"].replace(0, pd.NA)

    wide = wide.sort_values(["iso3", "year"], kind="stable")
    wide.to_csv(PROCESSED / "member_state_trade_year.csv", index=False)

    # Country endpoint and growth summary.
    summaries = []
    for (iso3, country), g in wide.groupby(["iso3", "country"], sort=True):
        g = g.sort_values("year")
        y2019 = g[g["year"] == 2019]
        y2024 = g[g["year"] == 2024]

        exp19 = y2019["exports_usd"].iloc[0] if len(y2019) else float("nan")
        exp24 = y2024["exports_usd"].iloc[0] if len(y2024) else float("nan")
        imp19 = y2019["imports_usd"].iloc[0] if len(y2019) else float("nan")
        imp24 = y2024["imports_usd"].iloc[0] if len(y2024) else float("nan")
        bal24 = y2024["trade_balance_usd"].iloc[0] if len(y2024) else float("nan")

        summaries.append({
            "iso3": iso3,
            "country": country,
            "first_year": int(g["year"].min()),
            "last_year": int(g["year"].max()),
            "observed_years": int(g["year"].nunique()),
            "exports_2019_usd": exp19,
            "exports_2024_usd": exp24,
            "imports_2019_usd": imp19,
            "imports_2024_usd": imp24,
            "export_cagr_2019_2024": cagr(exp19, exp24, 5),
            "import_cagr_2019_2024": cagr(imp19, imp24, 5),
            "trade_balance_2024_usd": bal24,
            "export_import_ratio_2024": (
                exp24 / imp24
                if pd.notna(exp24) and pd.notna(imp24) and imp24 != 0
                else float("nan")
            ),
        })

    summary = pd.DataFrame(summaries)

    for metric, rank_col, ascending in [
        ("exports_2024_usd", "export_rank_2024", False),
        ("imports_2024_usd", "import_rank_2024", False),
        ("trade_balance_2024_usd", "trade_balance_rank_2024", False),
    ]:
        summary[rank_col] = (
            summary[metric]
            .rank(method="min", ascending=ascending, na_option="bottom")
            .astype("Int64")
        )

    summary.to_csv(PROCESSED / "country_strategy_summary.csv", index=False)

    rankings = summary[
        [
            "iso3",
            "country",
            "exports_2024_usd",
            "export_rank_2024",
            "imports_2024_usd",
            "import_rank_2024",
            "trade_balance_2024_usd",
            "trade_balance_rank_2024",
            "export_import_ratio_2024",
            "export_cagr_2019_2024",
            "import_cagr_2019_2024",
        ]
    ].sort_values("export_rank_2024")
    rankings.to_csv(PROCESSED / "eu27_2024_rankings.csv", index=False)

    policy = pd.read_csv(POLICY)
    policy.to_csv(PROCESSED / "policy_facts.csv", index=False)

    expected_years = set(range(2019, 2025))
    quality_rows = []
    for iso3, g in wide.groupby("iso3"):
        years = set(g["year"].astype(int))
        quality_rows.append({
            "iso3": iso3,
            "observed_years": len(years),
            "missing_years": ",".join(str(y) for y in sorted(expected_years - years)),
            "missing_export_values": int(g["exports_usd"].isna().sum()),
            "missing_import_values": int(g["imports_usd"].isna().sum()),
        })

    quality = pd.DataFrame(quality_rows)
    quality.to_csv(PROCESSED / "trade_data_quality.csv", index=False)

    print(f"Country-year analytical rows: {len(wide):,}")
    print(f"Countries in summary: {len(summary):,}")
    print(f"2024 ranking rows: {len(rankings):,}")
    print(f"Policy facts: {len(policy):,}")


if __name__ == "__main__":
    main()
