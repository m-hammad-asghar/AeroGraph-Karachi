"""Simple test dashboard. Run from the repo root: streamlit run app/streamlit_app.py"""
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()
os.environ.setdefault("STORE_BACKEND", "hopsworks")  # must be set before importing store

from src import store  # noqa: E402

st.set_page_config(page_title="AeroGraph Karachi", layout="wide")
st.title("AeroGraph Karachi")
st.caption(f"Backend: {store.BACKEND} | times in Karachi time")

if st.sidebar.button("Refresh data"):
    st.cache_data.clear()
    store._pool_cache["df"] = None


def local(s):
    return s + pd.Timedelta(hours=5)


@st.cache_data(ttl=600, show_spinner="Reading data...")
def time_table(name):
    df = store.read_table(name)
    if df is not None:
        df.index = local(df.index)
    return df


@st.cache_data(ttl=600, show_spinner="Reading logs...")
def log_table(name):
    df = store.read_rows(name)
    if df is not None:
        df["time"] = local(df["time"])
    return df


def show_log(name, cols):
    df = log_table(name)
    if df is None:
        st.info(f"No data in {name} (or it could not be read, see terminal).")
    else:
        st.dataframe(df[cols].iloc[::-1].head(50), hide_index=True)


tab_fc, tab_raw, tab_alerts, tab_agents = st.tabs(["Forecast", "Observations", "Alerts & report", "Agents"])

with tab_fc:
    fc = time_table("forecasts")
    if fc is None:
        st.info("No forecasts found (or they could not be read, see terminal).")
    else:
        fc = fc.tail(24)
        first = fc.iloc[0]
        metrics = ["aqi", "temperature", "humidity", "precipitation", "uv_index", "wind_speed"]
        for col, m in zip(st.columns(len(metrics)), metrics):
            col.metric(m, f"{first[m]:.1f}")
        st.caption(f"Cards show {fc.index[0]:%d %b %H:%M}. Issued at (UTC): {fc['issued_at'].iloc[-1]}")
        pick = st.selectbox("Metric", metrics + ["rain_probability"])
        st.line_chart(fc[pick])
        st.dataframe(fc)

with tab_raw:
    raw = time_table("raw_observations")
    if raw is None:
        st.info("No observations found (or they could not be read, see terminal).")
    else:
        raw = raw.tail(72)
        pick = st.selectbox("Observed metric", ["aqi", "temperature", "humidity", "precipitation", "wind_speed"])
        st.line_chart(raw[pick])
        st.caption(f"Latest observation: {raw.index[-1]:%d %b %H:%M}")

with tab_alerts:
    st.subheader("Alert events")
    show_log("alerts", ["time", "event", "level", "label", "text"])
    st.subheader("Latest report")
    rep = log_table("weather_reports")
    if rep is None:
        st.info("No report yet.")
    else:
        st.markdown(f"**{rep['headline'].iloc[-1]}**")
        st.write(rep["body"].iloc[-1])

with tab_agents:
    st.subheader("Agent activity")
    show_log("agent_activity", ["time", "agent", "decision", "detail"])
    st.subheader("Failures")
    show_log("failure_log", ["time", "agent", "model", "error"])