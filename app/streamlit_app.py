"""Entry point. Run from the repo root: streamlit run app/streamlit_app.py"""
import streamlit as st

import data
import ui

st.set_page_config(page_title="AeroGraph Karachi", layout="wide", initial_sidebar_state="expanded")
st.markdown(ui.CSS, unsafe_allow_html=True)

def view(name, title, **kw):
    return st.Page(f"views/{name}.py", title=title, **kw)


sections = {
    "": [view("overview", "Overview", default=True)],
    "Weather": [view("forecast", "Forecast"), view("report", "Report"), view("alerts", "Alerts")],
    "Analytics": [view("eda", "EDA"), view("forecast_vs_actual", "Forecast vs Actual"),
                  view("models", "Models"), view("explain", "Explainability")],
    "Monitoring": [view("drift", "Drift"), view("agents", "Agents"), view("failures", "Failures")],
}
page = st.navigation(sections, position="top")

with st.sidebar:
    st.header("AeroGraph Karachi")
    st.caption("Weather and air quality analytics")
    st.divider()
    for section, items in sections.items():
        if section:
            st.caption(section.upper())
        for p in items:
            st.page_link(p)
    st.divider()
    state = data.agent_state()
    if state.get("last_run"):
        last = data.pd.Timestamp(state["last_run"]) + data.OFFSET
        st.caption(f"Last pipeline run: {last:%d %b %H:%M}")
    st.caption(f"Active alerts: {len(state.get('active_alerts', {}))}")

page.run()