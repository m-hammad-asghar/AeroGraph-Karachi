import pandas as pd
import streamlit as st

import data
import ui
from src.agents.alert import UNITS, evaluate

ui.header("Karachi Weather Dashboard", "Current conditions, alerts and 24-hour forecast (Karachi time)")

obs = ui.require(data.time_table("weather_features"), "observations")
fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
st.caption(f"Latest observation: {obs.index[-1]:%d %b %H:%M}")

# 1. Seven metric cards (rain chance comes from the first forecast hour)
now = obs[list(ui.METRICS)].ffill().iloc[-1]
now["rain_probability"] = fc["rain_probability"].iloc[0]
found = evaluate(fc)
ui.cards(now, found)

# 2. Alerts
st.subheader("Alerts for the next 24 hours")
if not found:
    st.success("No hazardous levels in the current forecast.")
for a in found.values():
    show = st.error if a["level"] in ("danger", "emergency") else st.warning
    show(f"**{a['label']}**: peak {a['peak']} {UNITS[a['metric']]} at "
         f"{pd.Timestamp(a['peak_time']):%d %b %H:%M}")

# 3. One forecast graph, switched by the buttons
st.subheader("24-hour forecast")
col = st.segmented_control("Metric", list(ui.CARDS), default="aqi", label_visibility="collapsed",
                           format_func=lambda c: ui.CARDS[c][0]) or "aqi"
ui.line(fc, col)