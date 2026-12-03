"""Store revenue dashboard for the store managers.

From this folder, in the JupyterLab terminal:  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from pipeline.settings import TABLE, SCHEMA
from pipeline.db import get_engine, is_postgres

st.set_page_config(page_title="Store revenue", layout="wide")
st.title("Store revenue against target")

engine = get_engine()

if is_postgres(engine):
    name = f"{SCHEMA}.{TABLE}"
else:
    name = TABLE

# Read the latest pipeline output
report = pd.read_sql(
    f"SELECT * FROM {name}",
    engine,
    parse_dates=["month"]
)

store = st.selectbox("Store", sorted(report["store_id"].unique()))
store_report = report[report["store_id"] == store].sort_values("month")

latest = store_report.iloc[-1]
left, right = st.columns(2)
left.metric(f"Revenue, {latest['month']:%B %Y}", f"£{latest['revenue']:,.2f}")
right.metric("Revenue as % of target", f"{latest['pct_of_target']:.1f}%")

st.bar_chart(store_report.set_index("month")[["revenue", "target_gbp"]], stack=False)
st.dataframe(store_report, hide_index=True)
