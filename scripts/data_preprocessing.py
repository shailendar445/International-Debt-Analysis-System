"""
Phase 1: Data Preprocessing
International Debt Analysis System
"""

import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────────
# 1. LOAD DATA
# ─────────────────────────────────────────────
def load_data(filepath):
    """Load CSV into a Pandas DataFrame."""
    df = pd.read_csv(filepath)
    print("✅ Dataset loaded successfully!")
    print(f"   Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\n📋 Columns:\n{list(df.columns)}")
    print(f"\n🔍 Data Types:\n{df.dtypes}")
    print(f"\n📊 First 5 Rows:\n{df.head()}")
    return df


# ─────────────────────────────────────────────
# 2. EXPLORE DATA
# ─────────────────────────────────────────────
def explore_data(df):
    """Basic exploration before cleaning."""
    print("\n" + "="*50)
    print("📈 BASIC EXPLORATION")
    print("="*50)
    print(f"\nTotal Records     : {len(df)}")
    print(f"Total Columns     : {len(df.columns)}")
    print(f"\nMissing Values:\n{df.isnull().sum()}")
    print(f"\nDuplicate Rows    : {df.duplicated().sum()}")
    print(f"\nUnique Countries  : {df['country_name'].nunique() if 'country_name' in df.columns else 'N/A'}")
    print(f"Unique Indicators : {df['indicator_name'].nunique() if 'indicator_name' in df.columns else 'N/A'}")
    print(f"\nStatistical Summary:\n{df.describe()}")


# ─────────────────────────────────────────────
# 3. CLEAN DATA
# ─────────────────────────────────────────────
def clean_data(df):
    """Full data cleaning pipeline."""
    print("\n" + "="*50)
    print("🧹 DATA CLEANING")
    print("="*50)

    # Step 1: Standardize column names (lowercase, no spaces)
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    print(f"\n✅ Columns standardized: {list(df.columns)}")

    # Step 2: Remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    print(f"✅ Duplicates removed: {before - len(df)} rows dropped")

    # Step 3: Handle missing values
    # Drop rows where both country and debt value are missing
    key_cols = [c for c in df.columns if 'debt' in c or 'value' in c]
    if key_cols:
        df = df.dropna(subset=key_cols, how='all')
        print(f"✅ Rows with all-null debt values dropped")

    # Fill remaining nulls in numeric columns with 0
    num_cols = df.select_dtypes(include=[np.number]).columns
    df[num_cols] = df[num_cols].fillna(0)
    print(f"✅ Numeric nulls filled with 0")

    # Step 4: Data type conversion
    # Convert debt/value column to float if it exists
    for col in df.columns:
        if 'debt' in col or 'value' in col:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    print(f"✅ Numeric columns converted")

    # Step 5: Strip whitespace from string columns
    str_cols = df.select_dtypes(include='object').columns
    for col in str_cols:
        df[col] = df[col].str.strip()
    print(f"✅ String whitespace stripped")

    print(f"\n📊 Cleaned Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"Remaining Nulls:\n{df.isnull().sum()}")
    return df


# ─────────────────────────────────────────────
# 4. SAVE CLEANED DATA
# ─────────────────────────────────────────────
def save_cleaned_data(df, output_path):
    """Save cleaned DataFrame to CSV."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\n✅ Cleaned data saved to: {output_path}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # ⚠️ Update this path to your actual CSV file location
    RAW_PATH     = "data/international_debt.csv"
    CLEANED_PATH = "data/cleaned_debt.csv"

    df = load_data(RAW_PATH)
    explore_data(df)
    df_clean = clean_data(df)
    save_cleaned_data(df_clean, CLEANED_PATH)

    print("\n🎉 Phase 1 Complete! Cleaned data is ready.")
    print(f"   Columns available: {list(df_clean.columns)}")
