"""Entry point. Run from the repo root: streamlit run app/streamlit_app.py"""
import streamlit as st

import data
import ui

st.set_page_config(page_title="AeroGraph Karachi", layout="wide", initial_sidebar_state="expanded")
st.markdown(ui.CSS, unsafe_allow_html=True)

pages = [
    st.Page("views/overview.py", title="Overview", default=True),
    st.Page("views/forecast.py", title="Forecast"),
    st.Page("views/report.py", title="Report"),
    st.Page("views/alerts.py", title="Alerts"),
    st.Page("views/analysis.py", title="Analysis"),
    st.Page("views/explain.py", title="Explainability"),
    st.Page("views/drift.py", title="Drift"),
    st.Page("views/agents.py", title="Agents"),
]
page = st.navigation(pages, position="top")

with st.sidebar:
    st.header("AeroGraph Karachi")
    st.caption("Weather and air quality analytics")
    st.divider()
    for p in pages:
        st.page_link(p)
    st.divider()
    state = data.agent_state()
    if state.get("last_run"):
        last = data.pd.Timestamp(state["last_run"]) + data.OFFSET
        st.caption(f"Last pipeline run: {last:%d %b %H:%M}")
    st.caption(f"Active alerts: {len(state.get('active_alerts', {}))}")

page.run()