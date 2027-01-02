import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data
import ui

st.markdown("""<style>
.block-container {max-width: 1300px;}
[class*="st-key-fa_"] {background: #fff; border-radius: 12px;}
.kpi {background: #fff; border: 1px solid #e2e8f0; border-top: 4px solid; border-radius: 10px;
      padding: 14px 16px; color: #64748b; font-size: .8rem;}
.kpi h4 {margin: 0; padding: 0; color: #0f172a; font-size: .95rem;}
.kpi b {display: block; font-size: 1.8rem; color: #0f172a;}
</style>""", unsafe_allow_html=True)

led = ui.require(data.log_table("forecast_ledger"), "forecast history")
obs = ui.require(data.time_table("weather_features"), "observations")
led = led[led["kind"] == "forecast"].copy()
led["target"] = pd.to_datetime(led["target_time"], utc=True).dt.tz_localize(None) + data.OFFSET
led["ahead"] = (led["target"] - led["time"]).dt.total_seconds() / 3600

left, right = st.columns([3, 1], vertical_alignment="bottom")
with left:
    st.title("Forecast vs Actual")
    st.caption("How close past forecasts were to what was observed (model evaluation)")
with right:
    st.caption(f"Karachi, Pakistan | Last updated: {obs.index[-1]:%d %b %H:%M}")

with st.container(border=True, key="fa_slider"):
    low, high = st.slider("Hours ahead forecast horizon", 1, 24, (1, 24))
    st.caption(f"Forecast horizon: {low} to {high} hours ahead")
led = led[(led["ahead"] > low - 1) & (led["ahead"] <= high)]


def match(col):
    f = led[led["metric"] == col].sort_values("time").drop_duplicates("target", keep="last")
    return f.set_index("target")[["forecast"]].join(obs[col].rename("actual")).dropna().sort_index()


def scores(d):
    err = d["forecast"] - d["actual"]
    return err.abs().mean(), (err ** 2).mean() ** 0.5, err.mean()


matched = {c: match(c) for c in ui.METRICS}


for tab, col in zip(st.tabs([ui.label(c) for c in ui.METRICS]), ui.METRICS):
    with tab:
        d = matched[col]
        if d.empty:
            st.info("No forecast hours have matching observations yet.")
            continue
        name, unit, _ = ui.METRICS[col]
        mae, rmse, bias = scores(d)
        direction = "over-prediction" if bias > 0 else "under-prediction" if bias < 0 else "no bias"
        for box, (title, full, value, note, color) in zip(st.columns(3), [
            ("MAE", "Mean Absolute Error", f"{mae:.2f}", "Average absolute deviation", "#3b82f6"),
            ("RMSE", "Root Mean Squared Error", f"{rmse:.2f}", "Penalizes larger errors", "#10b981"),
            ("Bias", "Mean Error", f"{bias:+.2f}", f"Direction: {direction}", "#8b5cf6"),
        ]):
            box.markdown(f'<div class="kpi" style="border-top-color:{color}"><h4>{title}</h4>{full}'
                         f'<b>{value} <small>{unit}</small></b>{note}</div>', unsafe_allow_html=True)

        fig = go.Figure()
        for sign in (1, -1):  # band of +/- MAE around the forecast
            fig.add_scatter(x=d.index, y=d["forecast"] + sign * mae, mode="lines", line_width=0,
                            fill="tonexty" if sign < 0 else None, fillcolor="rgba(56,189,248,.18)",
                            showlegend=False, hoverinfo="skip")
        for column, label, color in [("actual", "Actual observed", "#1d4ed8"),
                                     ("forecast", "Forecasted", "#38bdf8")]:
            fig.add_scatter(x=d.index, y=d[column], name=label, mode="lines+markers" if len(d) < 30 else "lines",
                            line=dict(color=color, width=2.5, shape="spline", smoothing=.5))
        err = d["forecast"] - d["actual"]
        worst = err.abs().idxmax()
        fig.add_annotation(x=worst, y=d.loc[worst, "actual"], bgcolor="#fff", bordercolor="#cbd5e1",
                           text=f"Max error: {err[worst]:+.1f} {unit}<br>at {worst:%d %b %H:%M}")
        fig.update_layout(template="plotly_white", height=360, hovermode="x unified", yaxis_title=unit,
                          margin=dict(l=10, r=10, t=10, b=10), xaxis_tickformat="%H:%M\n%d %b",
                          legend=dict(orientation="h", y=1.1, x=1, xanchor="right"))
        with st.container(border=True, key=f"fa_{col}"):
            st.markdown(f"**Actual vs Forecasted {name} Over Time** ({len(d)} matched hours)")
            st.plotly_chart(fig, key=f"fva_{col}", config={"displayModeBar": False})