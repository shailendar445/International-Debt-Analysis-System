

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import mysql.connector
import numpy as np

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="International Debt Analysis",
    page_icon="🌍",
    layout="wide"
)

# ─────────────────────────────────────────────
# ⚠️  UPDATE WITH YOUR MySQL CREDENTIALS
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host"    : "localhost",
    "user"    : "root",
    "password": "Golden@0415",
    "database": "international_debt_db"
}


# ─────────────────────────────────────────────
# DB Helper
# ─────────────────────────────────────────────
@st.cache_data
def run_query(query):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────
# Load Base Data
# ─────────────────────────────────────────────
@st.cache_data
def load_full_data():
    query = """
        SELECT c.country_name, c.country_code,
               i.indicator_name, i.indicator_code,
               d.debt_value
        FROM debt_data d
        JOIN countries  c ON d.country_id   = c.country_id
        JOIN indicators i ON d.indicator_id = i.indicator_id
    """
    return run_query(query)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.title("🌍 International Debt Analysis Dashboard")
st.markdown("**Source:** World Bank International Debt Statistics | **Built with:** Python, MySQL, Streamlit, Plotly")
st.divider()

# Load data
df = load_full_data()

if df.empty:
    st.warning("⚠️ No data loaded. Check your database connection in DB_CONFIG.")
    st.stop()

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────
st.sidebar.header("🔎 Filters")

all_countries = sorted(df["country_name"].unique())
selected_countries = st.sidebar.multiselect(
    "Select Countries", all_countries, default=all_countries[:10]
)

all_indicators = sorted(df["indicator_name"].unique())
selected_indicators = st.sidebar.multiselect(
    "Select Indicators", all_indicators, default=all_indicators[:5]
)

debt_min = float(df["debt_value"].min())
debt_max = float(df["debt_value"].max())
debt_range = st.sidebar.slider(
    "Debt Value Range (USD)",
    min_value=debt_min, max_value=debt_max,
    value=(debt_min, debt_max),
    format="%.0f"
)

# Apply filters
filtered = df[
    (df["country_name"].isin(selected_countries)) &
    (df["indicator_name"].isin(selected_indicators)) &
    (df["debt_value"].between(debt_range[0], debt_range[1]))
]

# ─────────────────────────────────────────────
# KPI METRICS
# ─────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("🌐 Total Countries", df["country_name"].nunique())
with col2:
    st.metric("📊 Total Indicators", df["indicator_name"].nunique())
with col3:
    st.metric("📋 Total Records", f"{len(df):,}")
with col4:
    st.metric("💰 Total Global Debt", f"${df['debt_value'].sum()/1e9:.2f}B")

st.divider()

# ─────────────────────────────────────────────
# CHART 1: Top 10 Countries by Total Debt
# ─────────────────────────────────────────────
st.subheader("📊 Top 10 Countries by Total Debt")

top10 = (df.groupby("country_name")["debt_value"]
           .sum()
           .sort_values(ascending=False)
           .head(10)
           .reset_index())
top10.columns = ["Country", "Total Debt"]

fig1 = px.bar(top10, x="Total Debt", y="Country", orientation="h",
              color="Total Debt", color_continuous_scale="Reds",
              title="Top 10 Countries – Total Debt (USD)")
fig1.update_layout(yaxis=dict(autorange="reversed"), height=420)
st.plotly_chart(fig1, use_container_width=True)

# ─────────────────────────────────────────────
# CHART 2: Indicator-wise Debt Distribution
# ─────────────────────────────────────────────
st.subheader("📈 Top 10 Indicators by Total Debt")

top_ind = (df.groupby("indicator_name")["debt_value"]
             .sum()
             .sort_values(ascending=False)
             .head(10)
             .reset_index())
top_ind.columns = ["Indicator", "Total Debt"]

fig2 = px.bar(top_ind, x="Total Debt", y="Indicator", orientation="h",
              color="Total Debt", color_continuous_scale="Blues",
              title="Top 10 Indicators – Total Debt (USD)")
fig2.update_layout(yaxis=dict(autorange="reversed"), height=420)
st.plotly_chart(fig2, use_container_width=True)

# ─────────────────────────────────────────────
# CHART 3: Pie – % Contribution Top 5 Countries
# ─────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("🥧 % Contribution – Top 5 Countries")
    country_debt = df.groupby("country_name")["debt_value"].sum().sort_values(ascending=False)
    top5   = country_debt.head(5)
    others = country_debt.iloc[5:].sum()
    pie_df = pd.DataFrame({
        "Country": list(top5.index) + ["Others"],
        "Debt"   : list(top5.values) + [others]
    })
    fig3 = px.pie(pie_df, names="Country", values="Debt",
                  color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig3, use_container_width=True)

with col_b:
    st.subheader("📉 Debt Distribution (Log Scale)")
    non_zero = df[df["debt_value"] > 0]["debt_value"]
    fig4 = px.histogram(np.log1p(non_zero), nbins=50,
                        labels={"value": "Log(Debt + 1)", "count": "Frequency"},
                        title="Debt Value Distribution")
    fig4.update_traces(marker_color="steelblue")
    st.plotly_chart(fig4, use_container_width=True)

# ─────────────────────────────────────────────
# CHART 4: Debt Category (High/Med/Low)
# ─────────────────────────────────────────────
st.subheader("🗂️ Country Debt Categories")

country_totals = df.groupby("country_name")["debt_value"].sum().reset_index()
country_totals.columns = ["Country", "Total Debt"]
country_totals["Category"] = pd.cut(
    country_totals["Total Debt"],
    bins=[-1, 10e9, 50e9, float("inf")],
    labels=["Low Debt", "Medium Debt", "High Debt"]
)

cat_count = country_totals["Category"].value_counts().reset_index()
cat_count.columns = ["Category", "Count"]

fig5 = px.bar(cat_count, x="Category", y="Count",
              color="Category",
              color_discrete_map={"High Debt": "#e74c3c", "Medium Debt": "#f39c12", "Low Debt": "#2ecc71"},
              title="Countries by Debt Category")
st.plotly_chart(fig5, use_container_width=True)

# ─────────────────────────────────────────────
# FILTERED DATA TABLE
# ─────────────────────────────────────────────
st.subheader("🔍 Filtered Data Table")
st.dataframe(filtered.sort_values("debt_value", ascending=False), use_container_width=True)
st.caption(f"Showing {len(filtered):,} records based on current filters")

st.divider()
