import pandas as pd
import streamlit as st

import dash_ui
import data
import ui
from src import registry
from src.agents.alert import UNITS, evaluate


@st.cache_data(ttl=600, show_spinner=False)
def champions():
    return registry.load_champions()


st.markdown(dash_ui.CSS, unsafe_allow_html=True)
obs = ui.require(data.time_table("weather_features"), "observations")
fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
today = (pd.Timestamp.now("UTC").tz_localize(None) + data.OFFSET).date()
latest = obs.index[-1]

@st.fragment(run_every="30s")
def header():
    now = pd.Timestamp.now("UTC").tz_localize(None) + data.OFFSET
    st.markdown(f'<div class="top"><div><h2>Karachi Weather Dashboard</h2>'
                f'<small>Current conditions, alerts and 24-hour forecast (Karachi time)</small></div>'
                f'<div style="text-align:right"><div style="font-size:1.8rem;font-weight:700;color:#0f172a">'
                f'{now:%d %b %H:%M}</div><div style="font-size:1.05rem;font-weight:600;color:#1e40af">'
                f'Karachi, Pakistan</div></div></div>', unsafe_allow_html=True)


header()
if fc.index[-1] < latest + pd.Timedelta(hours=23):
    st.warning("The forecast is out of date. Run: python -m src.run_hourly")

# cards
values = obs[list(ui.METRICS)].ffill().iloc[-1]
values["rain_probability"] = fc["rain_probability"].iloc[0]
history = {c: obs[c] for c in ui.METRICS}
history["rain_probability"] = fc["rain_probability"]
found = evaluate(fc)
dash_ui.cards(values, history, found)
dash_ui.alert_box(found, UNITS)

# one chart, switched by the buttons
with st.container(border=True, key="panel"):
    st.subheader("24-Hour Forecast & Analytics")
    col = st.segmented_control("Metric", list(ui.CARDS), default="aqi", label_visibility="collapsed",
                               format_func=lambda c: ui.CARDS[c][0]) or "aqi"
    seen = obs.loc[obs.index >= latest.normalize(), col] if col in obs else pd.Series(dtype=float)
    mae = champions().get(col, {}).get("mae")
    dash_ui.forecast_chart(seen, fc[col], col, mae, today)
    a, b, c = st.columns(3)
    a.metric("Lowest", f"{fc[col].min():.1f}")
    b.metric("Average", f"{fc[col].mean():.1f}")
    c.metric("Highest", f"{fc[col].max():.1f}", f"at {fc[col].idxmax():%d %b %H:%M}", delta_color="off")