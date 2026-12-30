"""Sidebar filters. One filtered frame feeds every page."""
import numpy as np
import pandas as pd
import streamlit as st
from data_processing import column_types

def reset():
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]

def search(df, term):
    if not term:
        return df
    mask = np.zeros(len(df), dtype=bool)
    for c in df.columns:
        mask |= df[c].astype(str).str.contains(term, case=False, regex=False).to_numpy()
    return df[mask]

def sidebar_filters(df):
    t = column_types(df)
    out = df
    with st.sidebar:
        st.subheader("Filters")
        st.button("Reset all filters", on_click=reset, type="primary", width="stretch")
        term = st.text_input("Search records", key="f_search", placeholder="name, city, product")
        for c in t["date"]:
            lo, hi = df[c].min().date(), df[c].max().date()
            picked = st.date_input(c, (lo, hi), lo, hi, key=f"f_{c}")
            if len(picked) == 2:
                out = out[out[c].between(pd.Timestamp(picked[0]), pd.Timestamp(picked[1]))]
        for i, c in enumerate(t["cat"]):
            options = sorted(df[c].astype(str).unique())
            if i == len(t["cat"]) - 1:  # last one is a dropdown, the rest multi-select
                one = st.selectbox(c, ["All"] + options, key=f"f_{c}")
                if one != "All":
                    out = out[out[c] == one]
            else:
                many = st.multiselect(c, options, key=f"f_{c}", placeholder="All")
                if many:
                    out = out[out[c].isin(many)]
        for c in t["num"]:
            lo, hi = df[c].min().item(), df[c].max().item()
            if lo < hi:
                a, b = st.slider(c, lo, hi, (lo, hi), key=f"f_{c}")
                out = out[out[c].between(a, b)]
    return search(out, term)
