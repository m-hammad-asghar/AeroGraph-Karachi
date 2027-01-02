"""Entry point. Run from the repo root: streamlit run app/streamlit_app.py"""
import streamlit as st

import data
import ui

st.set_page_config(page_title="AeroGraph Karachi", layout="wide", initial_sidebar_state="expanded")
st.markdown(ui.CSS, unsafe_allow_html=True)


def view(name, title):
    return st.Page(f"views/{name}.py", title=title)


sections = {
    "": [st.Page("dashboard.py", title="Dashboard", default=True)],
    "Weather": [view("forecast", "Forecast"), view("report", "Report"), view("alerts", "Alerts")],
    "Analytics": [view("eda", "EDA"), view("forecast_vs_actual", "Forecast vs Actual"),
                  view("models", "Models"), view("explain", "Explainability")],
    "Monitoring": [view("drift", "Drift"), view("agents", "Agents"), view("failures", "Failures")],
}
page = st.navigation(sections, expanded=True)

with st.sidebar:
    st.divider()
    state = data.agent_state()
    if state.get("last_run"):
        last = data.pd.Timestamp(state["last_run"]) + data.OFFSET
        st.caption(f"Last pipeline run: {last:%d %b %H:%M}")
    st.caption(f"Active alerts: {len(state.get('active_alerts', {}))}")

page.run()