import plotly.express as px
import streamlit as st

import data
import ui

ui.header("Exploratory Data Analysis", "Statistics, distributions, patterns and correlations")

df = ui.require(data.time_table("weather_features"), "feature data")
days = st.selectbox("Period", [7, 30, 90, 365], index=1, format_func=lambda d: f"Last {d} days")
df = df[df.index >= df.index.max() - data.pd.Timedelta(days=days)]
col = st.selectbox("Metric", list(ui.METRICS), format_func=ui.label)
name, unit, color = ui.METRICS[col]
s = df[col]

for c, (k, v) in zip(st.columns(5), [("Mean", s.mean()), ("Median", s.median()), ("Std dev", s.std()),
                                     ("Min", s.min()), ("Max", s.max())]):
    c.metric(k, f"{v:.1f}")
st.caption(f"{len(s)} rows, {s.isna().sum()} missing values")

st.subheader("Time series")
ui.line(df, col)

left, right = st.columns(2)
with left:
    st.subheader("Distribution")
    fig = px.histogram(df, x=col, nbins=30, color_discrete_sequence=[color])
    ui.show(fig)
with right:
    st.subheader("Average by hour of day")
    hourly = s.groupby(df.index.hour).mean()
    fig = px.bar(x=hourly.index, y=hourly.values, labels={"x": "Hour", "y": unit},
                 color_discrete_sequence=[color])
    ui.show(fig)

st.subheader("Correlation between metrics")
ui.show(px.imshow(df[list(ui.METRICS)].corr(), text_auto=".2f", zmin=-1, zmax=1,
                  color_continuous_scale="RdBu_r"), height=450)