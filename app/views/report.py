import streamlit as st

import data
import ui

ui.header("Weather Report", "News-style summary written by the report agent")

rep = ui.require(data.log_table("weather_reports"), "weather report")
last = rep.iloc[-1]
with st.container(border=True):
    st.subheader(last["headline"])
    st.caption(f"{last['time']:%d %b %Y, %H:%M} | Written by: {last['generated_by']}")
    st.write(last["body"])

with st.expander("Previous reports"):
    for _, r in rep.iloc[:-1].tail(5).iloc[::-1].iterrows():
        st.markdown(f"**{r['headline']}** ({r['time']:%d %b %H:%M})")
        st.write(r["body"])