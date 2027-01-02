"""Shared styling and components."""
import plotly.express as px
import streamlit as st

# column -> (label, unit, colour)
METRICS = {
    "aqi": ("Air Quality", "AQI", "#7c3aed"),
    "temperature": ("Temperature", "°C", "#ea580c"),
    "humidity": ("Humidity", "%", "#0891b2"),
    "precipitation": ("Precipitation", "mm/h", "#2563eb"),
    "uv_index": ("UV Index", "UV", "#ca8a04"),
    "wind_speed": ("Wind Speed", "km/h", "#059669"),
}
CARDS = {**METRICS, "rain_probability": ("Rain Chance", "%", "#4f46e5")}
LEVEL_COLORS = {"normal": "#16a34a", "watch": "#ca8a04", "warning": "#ea580c",
                "danger": "#dc2626", "emergency": "#7f1d1d"}

CSS = """
<style>
.block-container {padding-top: 3.5rem; max-width: 1200px;}
[data-testid="stSidebar"] {background: #0f172a;}
[data-testid="stSidebarNav"]::before {content: "AeroGraph Karachi"; display: block; color: #fff;
    font-size: 1.35rem; font-weight: 700; padding: 0 20px 18px;}
[data-testid="stSidebarNav"] span {color: #cbd5e1;}
[data-testid="stSidebarNavLink"] {border-radius: 8px; padding: 6px 12px;}
[data-testid="stSidebarNavLink"]:hover {background: rgba(255,255,255,.10);}
[data-testid="stSidebarNavLink"][aria-current="page"] {background: #2563eb;}
[data-testid="stSidebarNavLink"][aria-current="page"] span {color: #fff; font-weight: 600;}
[data-testid="stNavSectionHeader"] span {color: #93c5fd;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color: #cbd5e1;}
.cards {display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 8px 0 20px;}
@media (max-width: 1000px) {.cards {grid-template-columns: repeat(2, 1fr);}}
@media (max-width: 500px) {.cards {grid-template-columns: 1fr;}}
.card {background: #fff; border: 1px solid #e2e8f0; border-top: 4px solid; border-radius: 10px;
       padding: 16px;}
.card .name {color: #64748b; font-size: .85rem;}
.card .value {color: #0f172a; font-size: 1.9rem; font-weight: 700;}
.card .unit {font-size: .9rem; color: #64748b; margin-left: 4px;}
.card .status {font-size: .8rem; font-weight: 600;}
[data-testid="stSidebarHeader"] {height: 2rem; padding: 4px 12px; margin: 0;}
[data-testid="stSidebarNav"]::before {padding-bottom: 6px;}
[data-testid="stSidebarNavLink"] {padding: 1px 10px; margin-top: 0; margin-bottom: 0;}
[data-testid="stNavSectionHeader"] {min-height: 0; height: 1.6rem; margin: 2px 0 0;}
[data-testid="stSidebarNavSeparator"] {display: none;}
[data-testid="stSidebarUserContent"] {padding: 8px 12px 12px;}
.status-box {background: #fef3c7; color: #78350f; border-radius: 8px; padding: 8px 12px; font-size: .85rem;}
[data-testid="stSidebarHeader"] {height: 1rem;}
[data-testid="stSidebarNav"]::before {padding-bottom: 1.5vh;}
[data-testid="stSidebarNavLink"] {min-height: 4.2vh; padding: 2px 14px; margin: 0;}
[data-testid="stSidebarNavLink"] span {font-size: .95rem;}
[data-testid="stNavSectionHeader"] {height: 4.5vh; display: flex; align-items: flex-end; margin: 0;}
[data-testid="stSidebarUserContent"] {padding-top: 2vh;}
[data-testid="stSidebar"] [data-testid="stSpinner"],
[data-testid="stSidebar"] [data-testid="stSpinner"] *,
[data-testid="stSidebar"] [data-testid="stSkeleton"] {background: transparent !important; color: #cbd5e1 !important;}
</style>
"""


def header(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.divider()


def label(col):
    return METRICS[col][0]


def cards(current, alerts):
    by_metric = {}
    for a in alerts.values():
        by_metric.setdefault(a["metric"], a)
    html = ""
    for col, (name, unit, color) in CARDS.items():
        a = by_metric.get(col)
        level, text = (a["level"], a["label"]) if a else ("normal", "Normal")
        html += (f'<div class="card" style="border-top-color:{color}"><div class="name">{name}</div>'
                 f'<div class="value">{current[col]:.1f}<span class="unit">{unit}</span></div>'
                 f'<div class="status" style="color:{LEVEL_COLORS[level]}">{text}</div></div>')
    st.markdown(f'<div class="cards">{html}</div>', unsafe_allow_html=True)


def show(fig, height=340):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig)


def line(df, col):
    name, unit, color = CARDS[col]
    fig = px.area(df, x=df.index, y=col, labels={col: f"{name} ({unit})", "x": ""})
    fig.update_traces(line_color=color)
    show(fig)


def require(df, what):
    """Stop the page politely when a table is missing."""
    if df is None or df.empty:
        st.info(f"No {what} available yet.")
        st.stop()
    return df