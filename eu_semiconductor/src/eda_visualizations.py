"""
eda_visualizations.py
Exploratory Data Analysis — generates publication-quality charts for the report.
"""

import os
import sqlite3
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

warnings.filterwarnings("ignore")
DB_PATH    = "data/eu_semiconductor.db"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family":    "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.titleweight":  "bold",
    "axes.titlesize":    13,
})
PALETTE = ["#3B82F6","#EF4444","#22C55E","#F59E0B","#8B5CF6","#EC4899","#14B8A6"]

def db():
    return sqlite3.connect(DB_PATH)

# ── 1. EU vs Global Market Share ─────────────────────────────────────────────
def plot_market_share():
    df = pd.read_sql("""
        SELECT region, year, AVG(global_market_share_pct) AS share
        FROM competitor_benchmark
        GROUP BY region, year
    """, db())

    pivot = df.pivot(index="year", columns="region", values="share")
    fig, ax = plt.subplots(figsize=(12, 6))
    for i, col in enumerate(pivot.columns):
        lw = 3 if col == "EU" else 1.5
        ls = "-" if col == "EU" else "--"
        ax.plot(pivot.index, pivot[col], label=col, lw=lw, ls=ls, color=PALETTE[i % len(PALETTE)])

    ax.set_title("Global Semiconductor Market Share by Region (2015-2024)")
    ax.set_ylabel("Market Share (%)")
    ax.set_xlabel("Year")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/01_market_share_by_region.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 01_market_share_by_region.png")

# ── 2. Market Segment Growth ──────────────────────────────────────────────────
def plot_market_growth():
    df = pd.read_sql("""
        SELECT market_segment, year, eu_market_size_bn_eur
        FROM market_demand
    """, db())
    pivot = df.pivot(index="year", columns="market_segment", values="eu_market_size_bn_eur")

    fig, ax = plt.subplots(figsize=(12, 6))
    pivot.plot(ax=ax, marker="o", markersize=4)
    ax.set_title("EU Semiconductor Demand by Market Segment (2015-2024)")
    ax.set_ylabel("Market Size (Bn EUR)")
    ax.set_xlabel("Year")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/02_eu_market_segments.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 02_eu_market_segments.png")

# ── 3. Supply Chain Risk Heatmap ─────────────────────────────────────────────
def plot_supply_risk():
    df = pd.read_sql("""
        SELECT material, year, AVG(supply_risk_score) AS risk
        FROM supply_chain GROUP BY material, year
    """, db())
    pivot = df.pivot(index="material", columns="year", values="risk")

    fig, ax = plt.subplots(figsize=(14, 5))
    im = ax.imshow(pivot.values, aspect="auto", cmap="RdYlGn_r", vmin=1, vmax=10)
    ax.set_xticks(range(len(pivot.columns))); ax.set_xticklabels(pivot.columns, rotation=45)
    ax.set_yticks(range(len(pivot.index)));   ax.set_yticklabels(pivot.index)
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            ax.text(j, i, f"{pivot.values[i,j]:.1f}", ha="center", va="center",
                    fontsize=8, color="black")
    plt.colorbar(im, ax=ax, label="Risk Score (1=Low, 10=High)")
    ax.set_title("EU Supply Chain Risk Heatmap by Material & Year")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/03_supply_chain_risk_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 03_supply_chain_risk_heatmap.png")

# ── 4. Policy Investment Breakdown ────────────────────────────────────────────
def plot_policy():
    df = pd.read_sql("SELECT * FROM policy_investments", db())
    by_type = df.groupby("type")["budget_bn_eur"].sum().sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    by_type.plot(kind="barh", ax=axes[0], color=PALETTE[:len(by_type)])
    axes[0].set_title("EU Semiconductor Policy Investment by Type")
    axes[0].set_xlabel("Total Budget (Bn EUR)")
    for bar in axes[0].patches:
        axes[0].text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
                     f"€{bar.get_width():.1f}B", va="center", fontsize=9)

    by_country = df.groupby("country")["budget_bn_eur"].sum().sort_values(ascending=False).head(8)
    axes[1].bar(by_country.index, by_country.values,
                color=[PALETTE[i % len(PALETTE)] for i in range(len(by_country))])
    axes[1].set_title("Policy Investment by Country/Region (Top 8)")
    axes[1].set_ylabel("Budget (Bn EUR)")
    axes[1].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/04_policy_investments.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 04_policy_investments.png")

# ── 5. Top Companies – Revenue & R&D ─────────────────────────────────────────
def plot_companies():
    df = pd.read_sql("""
        SELECT company, country,
               SUM(revenue_bn_eur)   AS revenue,
               SUM(rnd_spend_bn_eur) AS rnd
        FROM company_financials
        WHERE year = 2024
        GROUP BY company
        ORDER BY revenue DESC LIMIT 10
    """, db())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(df))]

    axes[0].barh(df["company"], df["revenue"], color=colors)
    axes[0].set_title("Top 10 EU Semiconductor Companies – 2024 Revenue")
    axes[0].set_xlabel("Annual Revenue (Bn EUR)")
    axes[0].invert_yaxis()

    axes[1].scatter(df["revenue"], df["rnd"],
                    s=100, color=colors, edgecolors="white", zorder=3)
    for _, row in df.iterrows():
        axes[1].annotate(row["company"], (row["revenue"], row["rnd"]),
                         textcoords="offset points", xytext=(5, 3), fontsize=8)
    axes[1].set_xlabel("Revenue (Bn EUR)")
    axes[1].set_ylabel("R&D Spend (Bn EUR)")
    axes[1].set_title("Revenue vs R&D Spend (2024)")

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/05_company_revenue_rnd.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 05_company_revenue_rnd.png")

# ── 6. Workforce Gap by Country ───────────────────────────────────────────────
def plot_workforce():
    df = pd.read_sql("""
        SELECT country, AVG(talent_gap_score) AS gap,
               AVG(job_vacancy_rate_pct) AS vacancy
        FROM workforce
        WHERE year = 2024
        GROUP BY country
        ORDER BY gap DESC
    """, db())

    fig, ax = plt.subplots(figsize=(10, 5))
    x = range(len(df))
    bars = ax.bar(x, df["gap"], color=[PALETTE[i % len(PALETTE)] for i in x], width=0.5, label="Talent Gap Score")
    ax2 = ax.twinx()
    ax2.plot(x, df["vacancy"], "k--o", markersize=6, label="Vacancy Rate %")
    ax2.set_ylabel("Job Vacancy Rate (%)", color="black")

    ax.set_xticks(list(x)); ax.set_xticklabels(df["country"], rotation=30, ha="right")
    ax.set_title("EU Semiconductor Workforce Gap by Country (2024)")
    ax.set_ylabel("Average Talent Gap Score (1-10)")

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/06_workforce_gap_by_country.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 06_workforce_gap_by_country.png")

# ── 7. Subsidy vs Market Share Correlation ────────────────────────────────────
def plot_subsidy_share():
    df = pd.read_sql("""
        SELECT region, AVG(govt_subsidy_bn) AS subsidy,
               AVG(global_market_share_pct) AS share
        FROM competitor_benchmark
        GROUP BY region
    """, db())

    fig, ax = plt.subplots(figsize=(9, 6))
    for i, row in df.iterrows():
        c = "#3B82F6" if row["region"] == "EU" else PALETTE[i % len(PALETTE)]
        ax.scatter(row["subsidy"], row["share"], s=200, color=c, edgecolors="white", zorder=3)
        ax.annotate(row["region"], (row["subsidy"], row["share"]),
                    textcoords="offset points", xytext=(7, 4), fontsize=10, fontweight="bold")

    # trend line
    z = np.polyfit(df["subsidy"], df["share"], 1)
    xfit = np.linspace(df["subsidy"].min(), df["subsidy"].max(), 100)
    ax.plot(xfit, np.polyval(z, xfit), "r--", lw=1.5, alpha=0.7, label="Trend")
    ax.set_xlabel("Government Subsidy (Bn EUR)")
    ax.set_ylabel("Global Market Share (%)")
    ax.set_title("Government Subsidy vs Global Market Share by Region")
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/07_subsidy_vs_market_share.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✓ 07_subsidy_vs_market_share.png")


if __name__ == "__main__":
    print("Generating EDA visualizations...")
    plot_market_share()
    plot_market_growth()
    plot_supply_risk()
    plot_policy()
    plot_companies()
    plot_workforce()
    plot_subsidy_share()
    print(f"\nAll charts saved to {OUTPUT_DIR}/")
