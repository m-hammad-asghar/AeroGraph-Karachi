import streamlit as st

import data
import ui

ui.header("Agent Activity", "Execution status, decisions and failed calls")

state = data.agent_state()
results = state.get("last_results", {})
if results:
    for c, (agent, ok) in zip(st.columns(len(results)), results.items()):
        c.metric(f"{agent.title()} agent", "Success" if ok else "Failed")


def table(name, cols, empty):
    df = data.log_table(name)
    if df is None:
        st.info(empty)
    else:
        st.dataframe(df[cols].iloc[::-1].head(100), hide_index=True)


t1, t2, t3 = st.tabs(["Activity", "Failed calls", "LLM calls"])
with t1:
    table("agent_activity", ["time", "agent", "decision", "detail"], "No activity yet.")
with t2:
    table("failure_log", ["time", "agent", "model", "error", "latency_ms"], "No failures recorded.")
with t3:
    table("agent_call_log", ["time", "agent", "model", "status", "latency_ms", "attempt"], "No calls yet.")