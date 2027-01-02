import pandas as pd
import streamlit as st

import data
import ui
from src import registry

ui.header("Models", "Champion model currently serving each metric")


@st.cache_data(ttl=600, show_spinner="Reading model registry...")
def champions():
    return registry.load_champions()


champs = champions()
if not champs:
    st.info("No champion models found. Run: python -m src.train")
    st.stop()

df = pd.DataFrame.from_dict(champs, orient="index")
cols = [c for c in ["family", "version", "mae", "rmse", "r2", "brier", "roc_auc", "trained_at"] if c in df]
st.dataframe(df[cols])

for tab, metric in zip(st.tabs([m.replace("_", " ").title() for m in df.index]), df.index):
    with tab:
        info = {k: v for k, v in champs[metric].items() if not isinstance(v, (dict, list))}
        st.dataframe(pd.DataFrame({"property": list(info), "value": [str(v) for v in info.values()]}),
                     hide_index=True)