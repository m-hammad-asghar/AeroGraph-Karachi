import pandas as pd
import streamlit as st

import data
import ui
from src.agents.alert import RULES, UNITS, evaluate

ui.header("Hazardous Weather Alerts", "Threshold rules applied to the 24-hour forecast")

fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
found = evaluate(fc)
if not found:
    st.success("No hazardous levels in the current forecast.")
for a in found.values():
    msg = (f"**{a['label']}** ({a['level']}): peak {a['peak']} {UNITS[a['metric']]} at "
           f"{pd.Timestamp(a['peak_time']):%d %b %H:%M}")
    (st.error if a["level"] in ("danger", "emergency") else st.warning)(msg)

st.subheader("Alert history and advice")
log = data.log_table("alerts")
if log is None:
    st.info("No alert events yet.")
else:
    st.dataframe(log[["time", "event", "level", "label", "audience", "text"]].iloc[::-1], hide_index=True)

with st.expander("Alert thresholds"):
    st.dataframe(pd.DataFrame(
        [{"metric": col, "condition": f"{'>=' if d == 'ge' else '<='} {t}", "level": lvl, "alert": name}
         for col, d, tiers in RULES.values() for t, lvl, name in tiers]), hide_index=True)