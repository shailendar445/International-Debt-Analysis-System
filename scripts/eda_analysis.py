"""
Phase 2: Exploratory Data Analysis (EDA)
International Debt Analysis System
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Plot style
sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)
os.makedirs("outputs/plots", exist_ok=True)


def load_cleaned(path="data/cleaned_debt.csv"):
    df = pd.read_csv(path)
    print(f"✅ Cleaned data loaded: {df.shape}")
    return df


# ─────────────────────────────────────────────
# Detect the key column names dynamically
# ─────────────────────────────────────────────
def detect_columns(df):
    cols = df.columns.tolist()
    country_col   = next((c for c in cols if 'country' in c and 'code' not in c), None)
    indicator_col = next((c for c in cols if 'indicator' in c and 'code' not in c), None)
    debt_col      = next((c for c in cols if 'debt' in c or 'value' in c), None)
    print(f"🔍 Detected → Country: '{country_col}' | Indicator: '{indicator_col}' | Debt: '{debt_col}'")
    return country_col, indicator_col, debt_col


# ─────────────────────────────────────────────
# EDA 1: Statistical Summary
# ─────────────────────────────────────────────
def statistical_summary(df, debt_col):
    print("\n" + "="*50)
    print("📊 STATISTICAL SUMMARY")
    print("="*50)
    print(df[debt_col].describe())
    print(f"\nTotal Global Debt : ${df[debt_col].sum():,.2f}")
    print(f"Mean Debt         : ${df[debt_col].mean():,.2f}")
    print(f"Max Debt          : ${df[debt_col].max():,.2f}")
    print(f"Min Debt (>0)     : ${df[df[debt_col]>0][debt_col].min():,.2f}")


# ─────────────────────────────────────────────
# EDA 2: Top 10 Countries by Total Debt
# ─────────────────────────────────────────────
def plot_top10_countries(df, country_col, debt_col):
    top10 = (df.groupby(country_col)[debt_col]
               .sum()
               .sort_values(ascending=False)
               .head(10)
               .reset_index())

    plt.figure(figsize=(14, 6))
    sns.barplot(data=top10, x=debt_col, y=country_col, palette="Reds_r")
    plt.title("Top 10 Countries by Total Debt", fontsize=15, fontweight='bold')
    plt.xlabel("Total Debt (USD)")
    plt.ylabel("Country")
    plt.tight_layout()
    plt.savefig("outputs/plots/top10_countries.png", dpi=150)
    plt.show()
    print("✅ Plot saved: top10_countries.png")
    return top10


# ─────────────────────────────────────────────
# EDA 3: Bottom 10 Countries by Total Debt
# ─────────────────────────────────────────────
def plot_bottom10_countries(df, country_col, debt_col):
    bottom10 = (df[df[debt_col] > 0]
                  .groupby(country_col)[debt_col]
                  .sum()
                  .sort_values()
                  .head(10)
                  .reset_index())

    plt.figure(figsize=(14, 6))
    sns.barplot(data=bottom10, x=debt_col, y=country_col, palette="Blues")
    plt.title("Bottom 10 Countries by Total Debt", fontsize=15, fontweight='bold')
    plt.xlabel("Total Debt (USD)")
    plt.ylabel("Country")
    plt.tight_layout()
    plt.savefig("outputs/plots/bottom10_countries.png", dpi=150)
    plt.show()
    print("✅ Plot saved: bottom10_countries.png")


# ─────────────────────────────────────────────
# EDA 4: Debt Distribution by Indicator
# ─────────────────────────────────────────────
def plot_indicator_distribution(df, indicator_col, debt_col):
    top_indicators = (df.groupby(indicator_col)[debt_col]
                        .sum()
                        .sort_values(ascending=False)
                        .head(10)
                        .reset_index())

    plt.figure(figsize=(14, 7))
    sns.barplot(data=top_indicators, x=debt_col, y=indicator_col, palette="viridis")
    plt.title("Top 10 Debt Indicators by Total Debt", fontsize=15, fontweight='bold')
    plt.xlabel("Total Debt (USD)")
    plt.ylabel("Indicator")
    plt.tight_layout()
    plt.savefig("outputs/plots/top_indicators.png", dpi=150)
    plt.show()
    print("✅ Plot saved: top_indicators.png")


# ─────────────────────────────────────────────
# EDA 5: Debt Distribution Histogram
# ─────────────────────────────────────────────
def plot_debt_distribution(df, debt_col):
    non_zero = df[df[debt_col] > 0][debt_col]
    plt.figure(figsize=(12, 5))
    sns.histplot(np.log1p(non_zero), bins=50, color="steelblue", kde=True)
    plt.title("Distribution of Debt Values (Log Scale)", fontsize=15, fontweight='bold')
    plt.xlabel("Log(Debt + 1)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig("outputs/plots/debt_distribution.png", dpi=150)
    plt.show()
    print("✅ Plot saved: debt_distribution.png")


# ─────────────────────────────────────────────
# EDA 6: Country-wise % Contribution to Global Debt
# ─────────────────────────────────────────────
def plot_pie_top5(df, country_col, debt_col):
    country_debt = df.groupby(country_col)[debt_col].sum().sort_values(ascending=False)
    top5   = country_debt.head(5)
    others = country_debt.iloc[5:].sum()
    pie_data = pd.concat([top5, pd.Series({"Others": others})])

    plt.figure(figsize=(9, 9))
    pie_data.plot.pie(autopct='%1.1f%%', startangle=140,
                      colors=sns.color_palette("Set2", len(pie_data)))
    plt.title("Top 5 Countries % Contribution to Global Debt", fontsize=14, fontweight='bold')
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig("outputs/plots/pie_top5.png", dpi=150)
    plt.show()
    print("✅ Plot saved: pie_top5.png")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    df = load_cleaned("data/cleaned_debt.csv")
    country_col, indicator_col, debt_col = detect_columns(df)

    statistical_summary(df, debt_col)
    plot_top10_countries(df, country_col, debt_col)
    plot_bottom10_countries(df, country_col, debt_col)
    plot_indicator_distribution(df, indicator_col, debt_col)
    plot_debt_distribution(df, debt_col)
    plot_pie_top5(df, country_col, debt_col)

    print("\n🎉 Phase 2 Complete! All EDA plots saved in outputs/plots/")
