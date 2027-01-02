import streamlit as st

import data
import ui
from src.agents.alert import evaluate

ui.header("Karachi Weather Overview", "Current conditions (Karachi time)")

obs = ui.require(data.time_table("weather_features"), "observations")
fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
st.caption(f"Latest observation: {obs.index[-1]:%d %b %H:%M}")
ui.cards(obs[list(ui.METRICS)].ffill().iloc[-1], evaluate(fc))

rep = data.log_table("weather_reports")
if rep is not None:
    with st.container(border=True):
        st.subheader(rep["headline"].iloc[-1])
        st.write(rep["body"].iloc[-1].split("\n\n")[0])
        st.page_link("views/report.py", label="Read the full report")