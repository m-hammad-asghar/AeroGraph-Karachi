import plotly.express as px
import streamlit as st

import data
import ui

ui.header("Model Explainability", "Why the models predict what they predict")

ex = ui.require(data.log_table("explanations"), "explanations (run: python -m src.explain)")
ex = ex[ex["run_id"] == ex["run_id"].iloc[-1]]
col = st.selectbox("Metric", sorted(ex["metric"].unique()), format_func=ui.label)
st.caption(f"Generated: {ex['time'].iloc[-1]:%d %b %H:%M}. Metrics served by the naive baseline are not listed.")

for method, title, note in [("shap", "SHAP: overall feature importance", "Longer bar = stronger influence."),
                            ("lime", "LIME: latest forecast", "Positive raises the predicted change, "
                                                              "negative lowers it.")]:
    d = ex[(ex["metric"] == col) & (ex["method"] == method)]
    if d.empty:
        continue
    st.subheader(title)
    st.caption(note)
    d = d.sort_values("value", key=abs)
    ui.show(px.bar(d, x="value", y="feature", orientation="h"), height=450)