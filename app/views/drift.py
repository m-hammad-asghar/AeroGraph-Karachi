import pandas as pd
import plotly.express as px
import streamlit as st

import data
import ui
from src.agents.drift import MODEL_MAE_RATIO, PSI_THRESHOLD

ui.header("Drift Monitoring", "Changes in the data and in model accuracy")

dm = data.agent_state().get("drift_metrics")
if not dm:
    st.info("No drift check saved yet.")
else:
    st.caption(f"Last checked: {pd.Timestamp(dm['checked_at']) + data.OFFSET:%d %b %H:%M}")
    a, b = st.columns(2)
    a.metric("Data drift", "Detected" if dm["data_drift"] else "Not detected")
    b.metric("Model drift", "Detected" if dm["model_drift"] else "Not detected")
    for key, field, title, limit in [("data", "psi", "Data drift (PSI per feature)", PSI_THRESHOLD),
                                     ("model", "ratio", "Model drift (recent MAE / validation MAE)",
                                      MODEL_MAE_RATIO)]:
        st.subheader(title)
        if not dm[key]:
            st.info("Not enough data for this check yet.")
            continue
        d = pd.DataFrame(dm[key]).T.reset_index(names="name")
        fig = px.bar(d, x="name", y=field, labels={"name": ""})
        fig.add_hline(y=limit, line_dash="dash", line_color="#dc2626", annotation_text="threshold")
        ui.show(fig)
        st.dataframe(d, hide_index=True)

st.subheader("Drift events")
log = data.log_table("drift_log")
if log is None:
    st.info("No drift events recorded.")
else:
    st.dataframe(log[["time", "drift_type", "metric", "score", "threshold", "action"]].iloc[::-1],
                 hide_index=True)