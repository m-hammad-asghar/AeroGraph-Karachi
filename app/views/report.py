import io
import json
import textwrap
from html import escape

import pandas as pd
import streamlit as st
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure

import data
import ui

st.markdown("""<style>
[class*="st-key-rp_"] {background: #fff; border-radius: 12px;}
.meta {color: #64748b; font-size: .8rem;}
.tiles {display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin: 12px 0;}
.tile {background: #f1f5f9; border-radius: 8px; padding: 10px 12px; font-size: .75rem; color: #64748b;}
.tile b {display: block; font-size: 1.1rem; color: #0f172a;}
.warn {background: #fffbeb; border: 1px solid #fde68a; color: #92400e; border-radius: 8px; padding: 10px 14px;
       margin-bottom: 12px;}
.tag {display: inline-block; background: #e0e7ff; color: #3730a3; border-radius: 6px; padding: 1px 8px;
      font-size: .72rem; margin-right: 6px;}
</style>""", unsafe_allow_html=True)


def facts_of(row):
    try:
        return json.loads(row["facts"])
    except (TypeError, ValueError):
        return {}


@st.cache_data(show_spinner=False)
def make_pdf(headline, stamp, body):
    lines = textwrap.wrap(headline, 70) + [stamp, ""]
    for para in body.split("\n"):
        lines += textwrap.wrap(para, 90) or [""]
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        for start in range(0, len(lines), 45):
            page = Figure(figsize=(8.3, 11.7))
            text = "\n".join(lines[start:start + 45]).replace("$", r"\$")
            page.text(.08, .93, text, va="top", fontsize=11, linespacing=1.6)
            pdf.savefig(page)
    return buf.getvalue()


def pdf_button(row, label, key):
    stamp = f"{row['time']:%d %b %Y, %H:%M}"
    st.download_button(label, make_pdf(row["headline"], stamp, row["body"]),
                       f"report_{row['time']:%Y%m%d_%H%M}.pdf", "application/pdf",
                       icon=":material/picture_as_pdf:", key=key)


rep = ui.require(data.log_table("weather_reports"), "weather report")
last = rep.iloc[-1]
f = facts_of(last)

left, middle, right = st.columns([3, 2, 1], vertical_alignment="bottom")
with left:
    st.title("Weather Report")
    st.caption("Your daily Karachi weather briefing (Karachi time)")
with middle:
    view = st.segmented_control("Show", ["Latest", "Last 7 Days", "All"], default="Latest",
                                label_visibility="collapsed") or "Latest"
with right:
    pdf_button(last, "Export PDF", "top_pdf")

def latest_card():
    with st.container(border=True, key="rp_latest"):
        tiles = ""
        if f:
            hum = f.get("humidity_range_pct", ["-", "-"])
            for title, value, note in [
                ("Temperature", f"{f.get('temperature_low_c', '-')}°C - {f.get('temperature_high_c', '-')}°C", "Low - High"),
                ("Humidity", f"{hum[0]}% - {hum[1]}%", "Range"),
                ("Rain Chance", f"{f.get('rain_probability_max_pct', '-')}%", f"{f.get('rain_total_mm', '-')} mm total"),
                ("UV Index", f"{f.get('uv_peak', '-')}", f.get("uv_category_at_peak", "")),
            ]:
                tiles += f'<div class="tile">{title}<b>{value}</b>{escape(str(note))}</div>'
        body = "".join(f"<p>{escape(p)}</p>" for p in last["body"].split("\n") if p.strip())
        alerts = "".join(f'<div class="warn">⚠ {escape(a)}</div>' for a in f.get("alerts", []))
        badge = f'<span class="tag">AQI {f["aqi_peak"]} · {escape(f["aqi_category_at_peak"])}</span>' if "aqi_peak" in f else ""
        st.markdown(f'<div class="meta">LATEST REPORT</div><h3>{escape(last["headline"])}</h3>{badge}'
                    f'<div class="meta">{last["time"]:%d %b %Y, %H:%M} · Written by: {escape(last["generated_by"])} '
                    f'· Karachi, Pakistan</div><div class="tiles">{tiles}</div>{body}{alerts}',
                    unsafe_allow_html=True)

def report_list(items):
    query = st.text_input("Search", placeholder="Search reports", label_visibility="collapsed")
    if query:
        items = items[(items["headline"] + " " + items["body"]).str.contains(query, case=False, regex=False)]
    if items.empty:
        st.info("No reports found.")
    for i, row in items.head(50).iterrows():
        p = facts_of(row)
        tags = ""
        if p:
            tags = (f'<span class="tag">{p.get("temperature_low_c")}°C - {p.get("temperature_high_c")}°C</span>'
                    f'<span class="tag">AQI {p.get("aqi_peak")}</span>')
        with st.container(border=True, key=f"rp_{i}"):
            snippet = escape(" ".join(row["body"].split())[:160])
            st.markdown(f'<b>{escape(row["headline"])}</b> <span class="meta">{row["time"]:%d %b %H:%M}</span>'
                        f'<br>{tags}<div class="meta">{snippet}...</div>', unsafe_allow_html=True)
            pdf_button(row, "Download PDF", f"pdf_{i}")


if view == "Latest":
    latest_card()
else:
    items = rep.iloc[::-1]
    if view == "Last 7 Days":
        now = pd.Timestamp.now("UTC").tz_localize(None) + data.OFFSET
        items = items[items["time"] >= now - pd.Timedelta(days=7)]
    st.subheader(f"{view} ({len(items)} reports)")
    report_list(items)