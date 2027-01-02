"""Cards, alert box and forecast chart used only by the dashboard."""
import base64

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui

ICONS = {
    "aqi": '<path d="M3 8c3-3 6 3 9 0s6-3 9 0M3 14c3-3 6 3 9 0s6-3 9 0"/>',
    "temperature": '<path d="M14 14V5a2 2 0 0 0-4 0v9a4 4 0 1 0 4 0z"/>',
    "humidity": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.500 6-11 6-11zM9 14a3 3 0 0 0 3 3"/>',
    "precipitation": '<path d="M12 3s6 6.500 6 11a6 6 0 0 1-12 0c0-4.500 6-11 6-11z"/>',
    "uv_index": '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
    "wind_speed": '<path d="M3 9h11a3 3 0 1 0-3-3M3 13h15a3 3 0 1 1-3 3M3 17h6"/>',
    "rain_probability": '<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2"/><circle cx="17" cy="17" r="2"/>',
}

CSS = """
<style>
.block-container {max-width: 1400px;}
.top {display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 8px;}
.top h2 {margin: 0; padding: 0;}
.top small {color: #64748b;}
.grid {display: grid; grid-template-columns: repeat(7, 1fr); gap: 12px; margin: 16px 0;}
@media (max-width: 1300px) {.grid {grid-template-columns: repeat(4, 1fr);}}
@media (max-width: 700px) {.grid {grid-template-columns: repeat(2, 1fr);}}
.mc {background: #fff; border: 1px solid #e2e8f0; border-top: 4px solid; border-radius: 10px; padding: 12px;}
.mc .h {display: flex; justify-content: space-between; color: #64748b; font-size: .82rem;}
.mc .v {font-size: 1.6rem; font-weight: 700; color: #0f172a;}
.mc .v span {font-size: .8rem; font-weight: 400; margin-left: 3px;}
.pill {display: inline-block; font-size: .7rem; border-radius: 6px; padding: 2px 8px;}
.al {background: #fffbeb; border: 1px solid #fde68a; color: #92400e; border-radius: 10px;
     padding: 14px 18px; margin-bottom: 16px;}
.st-key-panel {background: #fff; border-radius: 12px;}
</style>
"""


def _img(body, color, box, width, height):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" fill="none" stroke="{color}" '
           f'stroke-width="1.8" stroke-linecap="round" preserveAspectRatio="none">{body}</svg>')
    data = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" width="{width}" height="{height}">'


def _spark(s, color):
    s = s.dropna().tail(24)
    if len(s) < 2:
        return ""
    span = s.max() - s.min()
    pts = " ".join(f"{i * 100 / (len(s) - 1):.1f},{22 - (v - s.min()) / span * 18 if span else 20:.1f}"
                   for i, v in enumerate(s))
    return _img(f'<polyline points="{pts}"/>', color, "0 0 100 24", "100%", 28)


def cards(values, history, alerts):
    worst = {a["metric"]: a for a in reversed(list(alerts.values()))}
    html = ""
    for col, (name, unit, color) in ui.CARDS.items():
        a = worst.get(col)
        level, text = (a["level"], a["label"]) if a else ("normal", "Normal")
        tone = ui.LEVEL_COLORS[level]
        html += (f'<div class="mc" style="border-top-color:{color}"><div class="h">{name}'
                 f'{_img(ICONS[col], color, "0 0 24 24", 18, 18)}</div>'
                 f'<div class="v">{values[col]:.1f}<span>{unit}</span></div>'
                 f'<div class="pill" style="color:{tone};background:{tone}1a">{text}</div>'
                 f'<div>{_spark(history[col], color)}</div></div>')
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def alert_box(alerts, units):
    if not alerts:
        st.success("No hazardous levels in the next 24 hours.")
        return
    lines = "<br>".join(f"{a['label']}: peak {a['peak']} {units[a['metric']]} at "
                        f"{pd.Timestamp(a['peak_time']):%d %b %H:%M}" for a in alerts.values())
    st.markdown(f'<div class="al"><b>⚠ Alerts for the next 24 hours</b><br>{lines}</div>',
                unsafe_allow_html=True)


def day_name(day, today):
    diff = (day - today).days
    return {-1: "Yesterday", 0: "Today", 1: "Tomorrow"}.get(diff, f"{day:%d %b}")


def forecast_chart(observed, forecast, col, mae, today):
    name, unit, color = ui.CARDS[col]
    fig = go.Figure()

    def trace(s, label, line_color, dash="solid", **kw):
        fig.add_scatter(x=s.index, y=s.values, name=label, mode="lines", **kw,
                        line=dict(color=line_color, width=3, dash=dash, shape="spline", smoothing=0.5))

    if mae:
        fig.add_scatter(x=forecast.index, y=forecast + mae, mode="lines", line_width=0,
                        showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=forecast.index, y=(forecast - mae).clip(lower=0), mode="lines", line_width=0,
                        fill="tonexty", fillcolor="rgba(100,116,139,.15)", name="Typical error (±MAE)",
                        hoverinfo="skip")
    observed = observed.dropna()
    if not observed.empty:
        trace(observed, "Observed", "#94a3b8")
    previous = observed.tail(1)
    for i, (day, part) in enumerate(forecast.groupby(forecast.index.date)):
        label = day_name(day, today)
        line_color = color if i == 0 else "#f97316"
        trace(pd.concat([previous, part]), f"{label} forecast", line_color, "solid" if i == 0 else "dash")
        previous = part.tail(1)
        middle = part.index[len(part) // 2]
        fig.add_annotation(x=middle, y=1.06, yref="paper", text=f"<b>{label} · {day:%d %b}</b>",
                           showarrow=False, font_color=line_color)
        if i:
            midnight = pd.Timestamp(day)
            fig.add_shape(type="line", x0=midnight, x1=midnight, y0=0, y1=1, yref="paper",
                          line=dict(color="#94a3b8", dash="dot"))
    fig.update_layout(template="plotly_white", height=420, hovermode="x unified",
                      margin=dict(l=10, r=10, t=40, b=10), yaxis_title=f"{name} ({unit})",
                      xaxis_tickformat="%H:%M\n%d %b", legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, key="dash_chart")