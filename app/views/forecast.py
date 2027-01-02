import io

import matplotlib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data
import ui

matplotlib.use("Agg")
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

st.markdown("""<style>
.block-container {max-width: 1400px;}
[class*="st-key-fc_"] {background: #fff; border-radius: 12px;}
.ch {display: flex; justify-content: space-between; flex-wrap: wrap; gap: 6px; font-weight: 700;}
.ch span {font-weight: 400; font-size: .75rem; background: #f1f5f9; border-radius: 6px;
          padding: 2px 8px; margin-left: 4px;}
button[aria-label="Download as CSV"] {display: none !important;}
</style>""", unsafe_allow_html=True)

fc = ui.require(data.time_table("forecasts"), "forecast").tail(24)
obs = data.time_table("weather_features")
issued = pd.to_datetime(fc["issued_at"].iloc[-1] if "issued_at" in fc else None, errors="coerce", utc=True)
updated = "unknown" if pd.isna(issued) else f"{issued.tz_localize(None) + data.OFFSET:%d %b %H:%M}"

names = {c: f"{n} ({u})" for c, (n, u, _) in ui.CARDS.items()}
table = fc[list(ui.CARDS) + ["wind_direction"]].rename(columns={**names, "wind_direction": "Wind Direction (°)"})
table.index = table.index.strftime("%d %b %H:%M")
table.index.name = "Time"


@st.cache_data(show_spinner=False)
def make_pdf(forecast, values, stamp):
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        fig = Figure(figsize=(11.7, 8.3))
        fig.suptitle(f"Karachi 24-Hour Forecast (updated {stamp}, Karachi time)", fontweight="bold")
        for i, (col, (name, unit, color)) in enumerate(list(ui.CARDS.items())[:6]):
            ax = fig.add_subplot(3, 2, i + 1)
            ax.plot(forecast.index, forecast[col], color=color)
            ax.fill_between(forecast.index, forecast[col], color=color, alpha=.15)
            ax.set_title(f"{name} ({unit})", fontsize=10)
            ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%H:%M"))
            ax.tick_params(labelsize=8)
        fig.tight_layout()
        pdf.savefig(fig)
        page = Figure(figsize=(11.7, 8.3))
        ax = page.add_subplot()
        ax.axis("off")
        ax.set_title("Hourly values", fontweight="bold")
        t = ax.table(cellText=[[f"{v:.2f}" for v in row] for row in values.values],
                     rowLabels=values.index, colLabels=[c.replace(" (", "\n(") for c in values.columns],
                     loc="center")
        t.auto_set_font_size(False)
        t.set_fontsize(7)
        t.scale(1, 1.25)
        for i in range(len(values.columns)):
            t[0, i].set_height(.06)
        pdf.savefig(page, bbox_inches="tight")
    return buf.getvalue()


left, right = st.columns([3, 1], vertical_alignment="bottom")
with left:
    st.title("24-Hour Forecast")
    st.caption("All metrics and hourly predictions (Karachi time)")
with right:
    st.caption(f"Updated: {updated} | Karachi, Pakistan")
    st.download_button("Download PDF", make_pdf(fc, table, updated), "karachi_forecast.pdf",
                       "application/pdf", icon=":material/picture_as_pdf:")

if obs is not None and fc.index[-1] < obs.index[-1] + pd.Timedelta(hours=23):
    st.warning("This forecast is out of date. Run: python -m src.run_hourly")


def panel(col):
    name, unit, color = ui.CARDS[col]
    s = fc[col]
    rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
    chips = "".join(f"<span>{k}: <b>{v:.1f}</b></span>"
                    for k, v in (("Min", s.min()), ("Avg", s.mean()), ("Max", s.max())))
    pad = (s.max() - s.min()) * .15 or 1
    fig = go.Figure(go.Scatter(
        x=s.index, y=s, mode="lines", name=name, fill="tozeroy",
        line=dict(color=color, width=2, shape="spline", smoothing=.5),
        fillgradient=dict(type="vertical", colorscale=[[0, f"rgba({rgb},0)"], [1, f"rgba({rgb},.35)"]])))
    fig.update_layout(template="plotly_white", height=180, margin=dict(l=5, r=5, t=5, b=5),
                      xaxis_tickformat="%H:%M", yaxis_range=[max(0, s.min() - pad), s.max() + pad])
    with st.container(border=True, key=f"fc_{col}"):
        st.markdown(f'<div class="ch">{name} ({unit})<div>{chips}</div></div>', unsafe_allow_html=True)
        st.plotly_chart(fig, key=f"chart_{col}", config={"displayModeBar": False})


cols = list(ui.METRICS)
for i in range(0, len(cols), 2):
    for box, col in zip(st.columns(2), cols[i:i + 2]):
        with box:
            panel(col)


def aqi_color(v):
    bg = "#dcfce7" if v <= 50 else "#fef9c3" if v <= 100 else "#ffedd5" if v <= 150 else "#fee2e2"
    return f"background-color: {bg}"


with st.container(border=True, key="fc_table"):
    st.subheader("Hourly Values")
    st.dataframe(table.style.map(aqi_color, subset=[names["aqi"]]).format("{:.2f}"))