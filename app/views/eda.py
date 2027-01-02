import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import ui

st.markdown("""<style>
.block-container {max-width: 1300px;}
[class*="st-key-ed_"] {background: #fff; border-radius: 12px;}
.stats {display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px;}
.stat {background: #f1f5f9; border-radius: 8px; padding: 10px 14px; font-size: .75rem; color: #64748b;}
.stat b {display: block; font-size: 1.4rem; color: #0f172a;}
</style>""", unsafe_allow_html=True)

df = ui.require(data.time_table("weather_features"), "feature data")

left, mid, right = st.columns([3, 1, 1], vertical_alignment="bottom")
with left:
    st.title("Exploratory Data Analysis")
    st.caption("Statistics, distributions, patterns and correlations (Karachi time)")
with mid:
    days = st.selectbox("Period", [7, 30, 90, 365], format_func=lambda d: f"Last {d} days")
with right:
    col = st.selectbox("Metric", list(ui.METRICS), format_func=ui.label)
st.caption("Data source: feature store (Open-Meteo, OpenWeather, AQICN)")

df = df[df.index >= df.index.max() - pd.Timedelta(days=days)]
name, unit, color = ui.METRICS[col]
s = df[col]

with st.container(border=True, key="ed_stats"):
    items = [("Mean", s.mean()), ("Median", s.median()), ("Std dev", s.std()), ("Min", s.min()), ("Max", s.max())]
    html = "".join(f'<div class="stat">{k}<b>{v:.1f}</b></div>' for k, v in items)
    html += f'<div class="stat">Sample size<b>{len(s)} rows</b>{s.isna().sum()} missing values</div>'
    st.markdown(f'<div class="stats">{html}</div>', unsafe_allow_html=True)


def card(key, title, fig, height=280):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=10, b=10))
    with st.container(border=True, key=f"ed_{key}"):
        st.markdown(f"**{title}**")
        st.plotly_chart(fig, key=f"eda_{key}", config={"displayModeBar": False})


# 1. time series: gradient area in the metric's colour
rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
pad = (s.max() - s.min()) * .15 or 1
fig = go.Figure(go.Scatter(
    x=s.index, y=s, mode="lines", fill="tozeroy", line=dict(color=color, width=2),
    fillgradient=dict(type="vertical", colorscale=[[0, f"rgba({rgb},0)"], [1, f"rgba({rgb},.45)"]])))
fig.update_layout(yaxis_title=unit, yaxis_range=[s.min() - pad, s.max() + pad])
card("series", f"{name} Time Series - Last {days} Days", fig)

a, b = st.columns(2)
with a:  # 2. histogram: teal outlined bars
    fig = px.histogram(df, x=col, nbins=30, color_discrete_sequence=["#14b8a6"])
    fig.update_traces(marker_line_color="#0f766e", marker_line_width=1)
    fig.update_layout(xaxis_title=unit, yaxis_title="Count")
    card("hist", "Distribution (Histogram)", fig)
with b:  # 3. hour of day: circular chart
    hourly = s.groupby(df.index.hour).mean()
    fig = go.Figure(go.Barpolar(
        theta=[h * 15 for h in hourly.index], r=hourly.values, width=13,
        customdata=list(hourly.index), hovertemplate="%{customdata}:00<br>%{r:.1f}<extra></extra>",
        marker=dict(color=hourly.values, colorscale="Sunset", showscale=True)))
    fig.update_layout(polar=dict(angularaxis=dict(direction="clockwise", rotation=90, tickmode="array",
                                                  tickvals=[0, 90, 180, 270],
                                                  ticktext=["00:00", "06:00", "12:00", "18:00"])))
    card("hour", "Average by Hour of Day", fig)

# 4. correlation: red/blue heatmap
corr = df[list(ui.METRICS)].corr().rename(index=ui.label, columns=ui.label)
card("corr", "Correlation Matrix (Pearson)",
     px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto"), 420)