"""
ml_models.py
Three ML models for EU semiconductor business strategy:
  1. Market Share Forecaster   – RandomForest regression on EU market share
  2. Supply Chain Risk Classifier – GradientBoosting to flag high-risk materials
  3. Workforce Gap Predictor   – Linear/Ridge regression for talent gap scores

Each model is trained, evaluated, and saved with joblib.
"""

import os
import sqlite3
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (mean_absolute_error, r2_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay)
from sklearn.pipeline import Pipeline
import joblib

warnings.filterwarnings("ignore")
DB_PATH = "data/eu_semiconductor.db"
MODEL_DIR = "models"
OUTPUT_DIR = "outputs"
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── helpers ─────────────────────────────────────────────────────────────────
def load_table(table: str) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    conn.close()
    return df

# ══════════════════════════════════════════════════════════════════════════════
# MODEL 1 – EU Market Share Forecaster (Regression)
# ══════════════════════════════════════════════════════════════════════════════
def train_market_share_model():
    print("\n" + "="*60)
    print("MODEL 1: EU Market Share Forecaster (Random Forest)")
    print("="*60)

    df = load_table("competitor_benchmark")
    le = LabelEncoder()
    df["region_enc"] = le.fit_transform(df["region"])

    FEATURES = ["region_enc", "year", "fab_count", "leading_edge_pct",
                "mature_node_pct", "avg_node_nm", "govt_subsidy_bn"]
    TARGET   = "global_market_share_pct"

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae  = mean_absolute_error(y_test, y_pred)
    r2   = r2_score(y_test, y_pred)
    cv   = cross_val_score(model, X, y, cv=5, scoring="r2").mean()

    print(f"  MAE  : {mae:.3f} pp")
    print(f"  R²   : {r2:.3f}")
    print(f"  CV R²: {cv:.3f}")

    # ── 2030 forecast for EU ─────────────────────────────────────────────────
    eu_enc = le.transform(["EU"])[0]
    future = pd.DataFrame({
        "region_enc":       [eu_enc] * 6,
        "year":             list(range(2025, 2031)),
        "fab_count":        [32, 35, 38, 42, 45, 48],
        "leading_edge_pct": [12, 16, 20, 24, 28, 32],
        "mature_node_pct":  [58, 55, 52, 48, 45, 42],
        "avg_node_nm":      [18, 16, 14, 12, 10, 8],
        "govt_subsidy_bn":  [43, 45, 47, 50, 52, 55],
    })
    future["predicted_market_share"] = model.predict(future)
    future["region"] = "EU"
    future.to_csv(f"{OUTPUT_DIR}/eu_market_share_forecast_2030.csv", index=False)
    print("\n  EU Market Share Forecast 2025-2030:")
    print(future[["year", "predicted_market_share"]].to_string(index=False))

    # ── Feature importance plot ──────────────────────────────────────────────
    feat_imp = pd.Series(model.feature_importances_, index=FEATURES).sort_values()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    feat_imp.plot(kind="barh", ax=axes[0], color="#3B82F6")
    axes[0].set_title("Feature Importance – Market Share Model", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Importance")

    # Actual vs Predicted scatter
    axes[1].scatter(y_test, y_pred, alpha=0.7, color="#6366F1", edgecolors="white", s=60)
    mn, mx = min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())
    axes[1].plot([mn, mx], [mn, mx], "r--", lw=1.5, label="Perfect fit")
    axes[1].set_xlabel("Actual Market Share (%)")
    axes[1].set_ylabel("Predicted Market Share (%)")
    axes[1].set_title(f"Actual vs Predicted  (R²={r2:.3f})", fontsize=13, fontweight="bold")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/model1_market_share.png", dpi=150, bbox_inches="tight")
    plt.close()

    joblib.dump((model, le), f"{MODEL_DIR}/market_share_forecaster.pkl")
    print(f"\n  Model saved → {MODEL_DIR}/market_share_forecaster.pkl")
    return {"mae": mae, "r2": r2, "cv_r2": cv, "forecast": future}

# ══════════════════════════════════════════════════════════════════════════════
# MODEL 2 – Supply Chain Risk Classifier (GradientBoosting)
# ══════════════════════════════════════════════════════════════════════════════
def train_supply_risk_model():
    print("\n" + "="*60)
    print("MODEL 2: Supply Chain Risk Classifier (Gradient Boosting)")
    print("="*60)

    df = load_table("supply_chain")
    # Label: HIGH risk if score > 6
    df["high_risk"] = (df["supply_risk_score"] > 6).astype(int)

    le_mat = LabelEncoder(); le_reg = LabelEncoder()
    df["material_enc"]       = le_mat.fit_transform(df["material"])
    df["source_region_enc"]  = le_reg.fit_transform(df["primary_source_region"])

    FEATURES = ["material_enc", "source_region_enc", "year",
                "eu_self_sufficiency_pct", "avg_lead_time_weeks",
                "price_index_2015_100", "eu_stockpile_months"]
    TARGET   = "high_risk"

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                         random_state=42, stratify=y)

    model = GradientBoostingClassifier(n_estimators=200, learning_rate=0.08,
                                       max_depth=4, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, target_names=["Low Risk", "High Risk"])
    print(report)

    # Confusion matrix
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    cm = confusion_matrix(y_test, y_pred)
    ConfusionMatrixDisplay(cm, display_labels=["Low Risk", "High Risk"]).plot(ax=axes[0], colorbar=False)
    axes[0].set_title("Confusion Matrix – Supply Risk Classifier", fontsize=12, fontweight="bold")

    # Risk score by material
    risk_by_mat = df.groupby("material")["supply_risk_score"].mean().sort_values(ascending=True)
    risk_by_mat.plot(kind="barh", ax=axes[1],
                     color=["#EF4444" if v > 6 else "#22C55E" for v in risk_by_mat.values])
    axes[1].axvline(6, color="orange", linestyle="--", lw=1.5, label="Risk threshold (6)")
    axes[1].set_title("Average Supply Risk Score by Material", fontsize=12, fontweight="bold")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/model2_supply_risk.png", dpi=150, bbox_inches="tight")
    plt.close()

    joblib.dump((model, le_mat, le_reg), f"{MODEL_DIR}/supply_risk_classifier.pkl")
    print(f"\n  Model saved → {MODEL_DIR}/supply_risk_classifier.pkl")
    return {"report": report}

# ══════════════════════════════════════════════════════════════════════════════
# MODEL 3 – Workforce Gap Predictor (Ridge Regression)
# ══════════════════════════════════════════════════════════════════════════════
def train_workforce_model():
    print("\n" + "="*60)
    print("MODEL 3: Workforce Gap Predictor (Ridge Regression)")
    print("="*60)

    df = load_table("workforce")

    le_c = LabelEncoder(); le_s = LabelEncoder()
    df["country_enc"]    = le_c.fit_transform(df["country"])
    df["skill_area_enc"] = le_s.fit_transform(df["skill_area"])

    FEATURES = ["country_enc", "skill_area_enc", "year",
                "graduates_annual", "current_workforce",
                "job_vacancy_rate_pct", "avg_salary_keur"]
    TARGET   = "talent_gap_score"

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("ridge",  Ridge(alpha=1.0))
    ])
    pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)
    mae  = mean_absolute_error(y_test, y_pred)
    r2   = r2_score(y_test, y_pred)
    cv   = cross_val_score(pipe, X, y, cv=5, scoring="r2").mean()

    print(f"  MAE  : {mae:.3f}")
    print(f"  R²   : {r2:.3f}")
    print(f"  CV R²: {cv:.3f}")

    # ── Top predicted gap areas ──────────────────────────────────────────────
    df["predicted_gap"] = pipe.predict(X)
    top_gaps = (df.groupby(["country", "skill_area"])["predicted_gap"]
                  .mean()
                  .sort_values(ascending=False)
                  .head(10)
                  .reset_index())
    top_gaps.to_csv(f"{OUTPUT_DIR}/workforce_gap_predictions.csv", index=False)
    print("\n  Top 10 Predicted Workforce Gap Areas:")
    print(top_gaps.to_string(index=False))

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].scatter(y_test, y_pred, alpha=0.6, color="#F59E0B", edgecolors="white", s=50)
    mn, mx = min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())
    axes[0].plot([mn, mx], [mn, mx], "r--", lw=1.5)
    axes[0].set_xlabel("Actual Gap Score")
    axes[0].set_ylabel("Predicted Gap Score")
    axes[0].set_title(f"Workforce Gap: Actual vs Predicted (R²={r2:.3f})", fontsize=12, fontweight="bold")

    top_gaps["label"] = top_gaps["country"] + "\n" + top_gaps["skill_area"]
    axes[1].barh(top_gaps["label"], top_gaps["predicted_gap"], color="#8B5CF6")
    axes[1].set_title("Top 10 Predicted Talent Gaps (Country × Skill)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Predicted Gap Score")
    axes[1].invert_yaxis()

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/model3_workforce_gap.png", dpi=150, bbox_inches="tight")
    plt.close()

    joblib.dump((pipe, le_c, le_s), f"{MODEL_DIR}/workforce_gap_predictor.pkl")
    print(f"\n  Model saved → {MODEL_DIR}/workforce_gap_predictor.pkl")
    return {"mae": mae, "r2": r2, "cv_r2": cv}


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    r1 = train_market_share_model()
    r2 = train_supply_risk_model()
    r3 = train_workforce_model()

    # Summary
    print("\n" + "="*60)
    print("ML TRAINING SUMMARY")
    print("="*60)
    print(f"  Market Share Forecaster  → R²={r1['r2']:.3f}  CV-R²={r1['cv_r2']:.3f}")
    print(f"  Supply Risk Classifier   → See classification report above")
    print(f"  Workforce Gap Predictor  → R²={r3['r2']:.3f}  CV-R²={r3['cv_r2']:.3f}")
    print("\nAll charts saved to outputs/")
    print("All models saved to models/")
