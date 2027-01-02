"""All data loading for the dashboard."""
import json
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")
os.environ.setdefault("STORE_BACKEND", "hopsworks")  # must be set before importing store

from src import store  # noqa: E402

OFFSET = pd.Timedelta(hours=5)  # UTC -> Karachi


@st.cache_data(ttl=600, show_spinner="Reading data...")
def time_table(name):
    df = store.read_table(name)
    if df is not None:
        df.index = df.index + OFFSET
    return df


@st.cache_data(ttl=600, show_spinner="Reading logs...")
def log_table(name):
    df = store.read_rows(name)
    if df is not None:
        df["time"] = df["time"] + OFFSET
    return df


def agent_state():
    """Latest shared agent state saved in the Forecast Ledger (times inside are UTC)."""
    led = log_table("forecast_ledger")
    if led is None:
        return {}
    rows = led[led["kind"] == "state"]
    return json.loads(rows.iloc[-1]["payload"]) if not rows.empty else {}


def refresh():
    st.cache_data.clear()
    store._pool_cache["df"] = None