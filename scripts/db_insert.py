"""
Phase 3: MySQL Database Setup & Data Insertion
International Debt Analysis System
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error


# ─────────────────────────────────────────────
# ⚠️  UPDATE THESE WITH YOUR MySQL CREDENTIALS
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host"    : "localhost",
    "user"    : "root",         
    "password": "Golden@0415",
    "database": "international_debt_db"
}


# ─────────────────────────────────────────────
# 1. Create Database & Tables
# ─────────────────────────────────────────────
CREATE_DB_SQL = "CREATE DATABASE IF NOT EXISTS international_debt_db;"

CREATE_COUNTRIES_TABLE = """
CREATE TABLE IF NOT EXISTS countries (
    country_id   INT AUTO_INCREMENT PRIMARY KEY,
    country_code VARCHAR(10)  NOT NULL UNIQUE,
    country_name VARCHAR(100) NOT NULL
);
"""

CREATE_INDICATORS_TABLE = """
CREATE TABLE IF NOT EXISTS indicators (
    indicator_id   INT AUTO_INCREMENT PRIMARY KEY,
    indicator_code VARCHAR(50)  NOT NULL UNIQUE,
    indicator_name VARCHAR(255) NOT NULL
);
"""

CREATE_DEBT_TABLE = """
CREATE TABLE IF NOT EXISTS debt_data (
    debt_id        INT AUTO_INCREMENT PRIMARY KEY,
    country_id     INT NOT NULL,
    indicator_id   INT NOT NULL,
    debt_value     DECIMAL(20, 2) DEFAULT 0,
    FOREIGN KEY (country_id)   REFERENCES countries(country_id),
    FOREIGN KEY (indicator_id) REFERENCES indicators(indicator_id)
);
"""


def get_connection(include_db=True):
    config = DB_CONFIG.copy()
    if not include_db:
        config.pop("database")
    return mysql.connector.connect(**config)


def setup_database():
    """Create database and all tables."""
    try:
        # Create DB first (no database selected)
        conn = get_connection(include_db=False)
        cursor = conn.cursor()
        cursor.execute(CREATE_DB_SQL)
        print("✅ Database created / verified")
        conn.close()

        # Now create tables
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(CREATE_COUNTRIES_TABLE)
        cursor.execute(CREATE_INDICATORS_TABLE)
        cursor.execute(CREATE_DEBT_TABLE)
        conn.commit()
        print("✅ Tables created: countries, indicators, debt_data")
        conn.close()

    except Error as e:
        print(f"❌ Error: {e}")


# ─────────────────────────────────────────────
# 2. Insert Data from Cleaned CSV
# ─────────────────────────────────────────────
def insert_data(csv_path="data/cleaned_debt.csv"):
    """Load cleaned CSV and insert into MySQL tables."""
    df = pd.read_csv(csv_path)

    # Auto-detect columns
    cols = df.columns.tolist()
    country_name_col  = next((c for c in cols if 'country' in c and 'code' not in c), None)
    country_code_col  = next((c for c in cols if 'country' in c and 'code' in c), None)
    ind_name_col      = next((c for c in cols if 'indicator' in c and 'code' not in c), None)
    ind_code_col      = next((c for c in cols if 'indicator' in c and 'code' in c), None)
    debt_col          = next((c for c in cols if 'debt' in c or 'value' in c), None)

    print(f"📋 Columns used → Country: {country_name_col}, Indicator: {ind_name_col}, Debt: {debt_col}")

    try:
        conn   = get_connection()
        cursor = conn.cursor()

        # --- Insert Countries ---
        countries = df[[country_code_col, country_name_col]].drop_duplicates()
        country_map = {}
        for _, row in countries.iterrows():
            cursor.execute(
                "INSERT IGNORE INTO countries (country_code, country_name) VALUES (%s, %s)",
                (row[country_code_col], row[country_name_col])
            )
        conn.commit()

        # Build country_code → country_id map
        cursor.execute("SELECT country_id, country_code FROM countries")
        country_map = {row[1]: row[0] for row in cursor.fetchall()}
        print(f"✅ Countries inserted: {len(country_map)}")

        # --- Insert Indicators ---
        indicators = df[[ind_code_col, ind_name_col]].drop_duplicates()
        for _, row in indicators.iterrows():
            cursor.execute(
                "INSERT IGNORE INTO indicators (indicator_code, indicator_name) VALUES (%s, %s)",
                (row[ind_code_col], row[ind_name_col])
            )
        conn.commit()

        # Build indicator_code → indicator_id map
        cursor.execute("SELECT indicator_id, indicator_code FROM indicators")
        indicator_map = {row[1]: row[0] for row in cursor.fetchall()}
        print(f"✅ Indicators inserted: {len(indicator_map)}")

        # --- Insert Debt Data (batch insert) ---
        debt_records = []
        for _, row in df.iterrows():
            c_id = country_map.get(row[country_code_col])
            i_id = indicator_map.get(row[ind_code_col])
            if c_id and i_id:
                debt_records.append((c_id, i_id, float(row[debt_col])))

        cursor.executemany(
            "INSERT INTO debt_data (country_id, indicator_id, debt_value) VALUES (%s, %s, %s)",
            debt_records
        )
        conn.commit()
        print(f"✅ Debt records inserted: {len(debt_records)}")
        conn.close()
        print("\n🎉 Phase 3 Complete! All data loaded into MySQL.")

    except Error as e:
        print(f"❌ DB Error: {e}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    setup_database()
    insert_data("data/cleaned_debt.csv")
