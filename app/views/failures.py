import plotly.express as px
import streamlit as st

import data
import ui

ui.header("Failures", "Failed agent and model calls")

df = data.log_table("failure_log")
if df is None or df.empty:
    st.success("No failures recorded.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Total failures", len(df))
b.metric("Last 24 hours", int((df["time"] >= data.pd.Timestamp.now("UTC").tz_localize(None)
                               + data.OFFSET - data.pd.Timedelta(hours=24)).sum()))
c.metric("Last failure", f"{df['time'].max():%d %b %H:%M}")

counts = df.groupby("agent").size().reset_index(name="failures")
ui.show(px.bar(counts, x="agent", y="failures"))
st.dataframe(df[["time", "agent", "model", "error", "latency_ms"]].iloc[::-1].head(200), hide_index=True)