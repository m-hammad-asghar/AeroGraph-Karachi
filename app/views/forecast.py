import pandas as pd
import streamlit as st

import data
import ui

ui.header("24-Hour Forecast", "All six metrics (Karachi time)")

fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
obs = data.time_table("weather_features")
if obs is not None and fc.index[-1] < obs.index[-1] + pd.Timedelta(hours=23):
    st.warning("This forecast is out of date. Run: python -m src.run_hourly")

for tab, col in zip(st.tabs([ui.label(c) for c in ui.METRICS]), ui.METRICS):
    with tab:
        a, b, c = st.columns(3)
        a.metric("Minimum", f"{fc[col].min():.1f}")
        b.metric("Average", f"{fc[col].mean():.1f}")
        c.metric("Maximum", f"{fc[col].max():.1f}")
        ui.line(fc, col)

st.subheader("Hourly values")
st.dataframe(fc[list(ui.METRICS) + ["rain_probability", "wind_direction"]])