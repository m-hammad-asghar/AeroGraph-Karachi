import plotly.express as px
import streamlit as st

import data
import ui

ui.header("Model Explainability", "Select a metric to see only its charts")

ex = ui.require(data.log_table("explanations"), "explanations (run: python -m src.explain)")
ex = ex[ex["run_id"] == ex["run_id"].iloc[-1]]
st.caption(f"Generated: {ex['time'].iloc[-1]:%d %b %H:%M}")

for tab, col in zip(st.tabs([ui.label(c) for c in ui.METRICS]), ui.METRICS):
    with tab:
        rows = ex[ex["metric"] == col]
        if rows.empty:
            st.info(f"No explanation for {ui.label(col)}. It may be served by the naive baseline.")
            continue
        for method, title in [("shap", "SHAP: overall feature importance"),
                              ("lime", "LIME: latest forecast")]:
            d = rows[rows["method"] == method]
            if d.empty:
                continue
            st.subheader(f"{ui.label(col)} - {title}")
            fig = px.bar(d.sort_values("value", key=abs), x="value", y="feature", orientation="h",
                         color_discrete_sequence=[ui.METRICS[col][2]])
            fig.update_layout(template="plotly_white", height=450, margin=dict(l=10, r=10, t=30, b=10))
            st.plotly_chart(fig, key=f"{method}_{col}")