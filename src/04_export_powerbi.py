from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
POWERBI = ROOT / "data" / "powerbi"
POWERBI.mkdir(parents=True, exist_ok=True)

FILES = [
    "member_state_trade_year.csv",
    "country_strategy_summary.csv",
    "eu27_2024_rankings.csv",
    "policy_facts.csv",
]


def main():
    for name in FILES:
        src = PROCESSED / name
        dst = POWERBI / name
        if not src.exists():
            raise FileNotFoundError(f"Missing {src}.")
        shutil.copy2(src, dst)
        print(f"Exported {dst}")


if __name__ == "__main__":
    main()
