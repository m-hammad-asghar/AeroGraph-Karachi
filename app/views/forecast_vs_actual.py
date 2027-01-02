import pandas as pd
import plotly.express as px
import streamlit as st

import data
import ui

ui.header("Forecast vs Actual", "How close past forecasts were to what was observed")

led = ui.require(data.log_table("forecast_ledger"), "forecast history")
obs = ui.require(data.time_table("weather_features"), "observations")
led = led[led["kind"] == "forecast"].copy()
led["target"] = pd.to_datetime(led["target_time"], utc=True).dt.tz_localize(None) + data.OFFSET
led["issued"] = led["time"]
led["hours_ahead"] = (led["target"] - led["issued"]).dt.total_seconds() / 3600

low, high = st.slider("Hours ahead", 1, 24, (1, 24))
led = led[led["hours_ahead"].between(low - 1, high)]

for tab, col in zip(st.tabs([ui.label(c) for c in ui.METRICS]), ui.METRICS):
    with tab:
        f = led[led["metric"] == col].sort_values("issued").drop_duplicates("target", keep="last")
        d = f.set_index("target")[["forecast"]].join(obs[col].rename("actual")).dropna().sort_index()
        if d.empty:
            st.info("No forecast hours have matching observations yet.")
            continue
        err = d["forecast"] - d["actual"]
        a, b, c = st.columns(3)
        a.metric("MAE", f"{err.abs().mean():.2f}")
        b.metric("RMSE", f"{(err ** 2).mean() ** 0.5:.2f}")
        c.metric("Bias", f"{err.mean():+.2f}")
        fig = px.line(d, y=["actual", "forecast"], labels={"value": ui.METRICS[col][1], "target": ""})
        ui.show(fig)