"""Entry point. Run from the repo root: streamlit run app/streamlit_app.py"""
import streamlit as st

import data
import ui

st.set_page_config(page_title="AeroGraph Karachi", layout="wide", initial_sidebar_state="expanded")
st.markdown(ui.CSS, unsafe_allow_html=True)


def view(name, title, icon):
    return st.Page(f"views/{name}.py", title=title, icon=f":material/{icon}:")


sections = {
    "": [st.Page("dashboard.py", title="Dashboard", icon=":material/home:", default=True)],
    "Weather": [view("forecast", "Forecast", "cloud"), view("report", "Report", "description"),
                view("alerts", "Alerts", "notifications")],
    "Analytics": [view("eda", "EDA", "monitoring"), view("forecast_vs_actual", "Forecast vs Actual", "trending_up"),
                  view("models", "Models", "deployed_code"), view("explain", "Explainability", "chat")],
    "Monitoring": [view("drift", "Drift", "show_chart"), view("agents", "Agents", "smart_toy"),
                   view("failures", "Failures", "warning")],
}
page = st.navigation(sections, expanded=True)

with st.sidebar:
    state = data.agent_state()
    last = "not available"
    if state.get("last_run"):
        last = f"{data.pd.Timestamp(state['last_run']) + data.OFFSET:%d %b %H:%M}"
    st.markdown(f'<div class="status-box">Last pipeline run: <b>{last}</b><br>'
                f'Active alerts: <b>{len(state.get("active_alerts", {}))}</b></div>',
                unsafe_allow_html=True)

page.run()