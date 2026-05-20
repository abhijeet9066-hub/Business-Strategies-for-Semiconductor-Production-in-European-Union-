"""
main.py
End-to-end pipeline: Generate data → Load DB → EDA → ML Models
Run from the project root: python main.py
"""

import os
import sys
import time

def banner(msg):
    print("\n" + "━"*62)
    print(f"  {msg}")
    print("━"*62)

def run_step(label, module_path, func=None):
    banner(label)
    t = time.time()
    sys.path.insert(0, os.path.dirname(module_path))
    mod_name = os.path.splitext(os.path.basename(module_path))[0]

    import importlib.util
    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if func:
        getattr(mod, func)()

    elapsed = time.time() - t
    print(f"\n  ✅ Done in {elapsed:.1f}s")

if __name__ == "__main__":
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)

    print("""
╔══════════════════════════════════════════════════════════════╗
║  EU Semiconductor Business Strategy Analysis Pipeline        ║
║  Python | SQL | Machine Learning | Real-World Data           ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Step 1 – Generate synthetic-realistic datasets
    from src.generate_data import (make_revenue_data, make_market_demand,
                                    make_supply_chain, make_policy_investments,
                                    make_workforce, make_competitor_benchmark)
    import pandas as pd, os as _os
    banner("STEP 1 — Generating Datasets")
    _os.makedirs("data", exist_ok=True)
    make_revenue_data().to_csv("data/company_financials.csv", index=False)
    make_market_demand().to_csv("data/market_demand.csv", index=False)
    make_supply_chain().to_csv("data/supply_chain.csv", index=False)
    make_policy_investments().to_csv("data/policy_investments.csv", index=False)
    make_workforce().to_csv("data/workforce.csv", index=False)
    make_competitor_benchmark().to_csv("data/competitor_benchmark.csv", index=False)
    print("  ✓ All CSVs written to data/")

    # Step 2 – Build SQLite DB
    banner("STEP 2 — Building SQLite Database")
    from src.db_setup import build_database
    build_database()

    # Step 3 – EDA
    banner("STEP 3 — Exploratory Data Analysis")
    from src.eda_visualizations import (plot_market_share, plot_market_growth,
                                         plot_supply_risk, plot_policy,
                                         plot_companies, plot_workforce,
                                         plot_subsidy_share)
    plot_market_share(); plot_market_growth(); plot_supply_risk()
    plot_policy(); plot_companies(); plot_workforce(); plot_subsidy_share()

    # Step 4 – ML Models
    banner("STEP 4 — Training ML Models")
    from src.ml_models import (train_market_share_model,
                                train_supply_risk_model,
                                train_workforce_model)
    r1 = train_market_share_model()
    r2 = train_supply_risk_model()
    r3 = train_workforce_model()

    # Final summary
    banner("PIPELINE COMPLETE")
    print(f"  📁 data/       — 6 CSV datasets + SQLite DB")
    print(f"  📁 outputs/    — SQL query results + 7 EDA charts + ML charts + forecasts")
    print(f"  📁 models/     — 3 trained ML models (.pkl)")
    print(f"\n  Model Scores:")
    print(f"    Market Share Forecaster  R²={r1['r2']:.3f}")
    print(f"    Workforce Gap Predictor  R²={r3['r2']:.3f}")
    print(f"\n  EU Market Share Forecast 2030:")
    print(r1["forecast"][["year","predicted_market_share"]].to_string(index=False))
