"""EmanInsights: run with  streamlit run app.py"""
from pathlib import Path
import pandas as pd
import streamlit as st
import charts
from data_processing import load, column_types, outlier_table
from filters import sidebar_filters, search
from insights import findings
from styles import CSS, cards

LOGO = Path(__file__).parent / "assets" / "logo.png"
st.set_page_config(page_title="EmanInsights", page_icon="📊", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading and cleaning data...")
def get_data():
    return load()

def csv(frame, index=False):
    return frame.to_csv(index=index).encode("utf-8")

def show(name, df, m):
    png = charts.to_png(charts.CHARTS[name](df, m))
    st.image(png, width="stretch")
    st.download_button(f"Download {name.lower()} PNG", png, f"{name.replace(' ', '_')}.png", "image/png", key=f"png_{name}")

def grid(names, df, m):
    for i in range(0, len(names), 2):
        for col, name in zip(st.columns(2), names[i:i+2]):
            with col:
                show(name, df, m)

try:
    raw, data, log, filename = get_data()
except Exception as e:
    st.error(f"Could not load the dataset: {e}")
    st.stop()

PAGES = ["Overview", "Data Exploration", "Statistical Analysis", "Data Visualizations",
         "Correlation Analysis", "Dataset Explorer", "Insights & Findings", "About Project"]
with st.sidebar:
    st.image(str(LOGO), width=190)
    page = st.radio("Navigation", PAGES, key="page")
df = sidebar_filters(data)

st.markdown('<div class="hero"><h1>EmanInsights sales dashboard</h1>Explore orders by product, city, status and date.</div>', unsafe_allow_html=True)
if df.empty:
    st.warning("No records match these filters. Widen a range or press Reset all filters.")
    st.stop()

t = column_types(df)
m = charts.mapping(data, column_types(data))
num, label = m["num"], charts.nice(m["num"])
st.caption(f"Showing {len(df):,} of {len(data):,} records")

if page == "Overview":
    valid = df[df["status"] != "Cancelled"] if "status" in df else df
    st.markdown(cards([
        ("🧾", "Total records", f"{len(df):,}", "Orders in the current selection"),
        ("💰", f"Sum of {label}", f"{df[num].sum()/1e9:,.2f} B", "All statuses, including cancelled"),
        ("✅", "Excluding cancelled", f"{valid[num].sum()/1e9:,.2f} B", "Includes pending and shipped"),
        ("📐", f"Average {label}", f"{df[num].mean():,.0f}", "Per order"),
        ("⬆️", "Highest order", f"{df[num].max():,.0f}", label),
        ("⬇️", "Lowest order", f"{df[num].min():,.0f}", label),
        ("🗂️", "Features", f"{df.shape[1]}", f"{len(t['num'])} numeric, {len(t['cat'])} categorical"),
        ("🧹", "Missing / duplicates", f"{int(df.isna().sum().sum())} / {int(df.duplicated().sum())}", "After cleaning"),
    ]), unsafe_allow_html=True)
    grid(["Line chart", "Bar chart"], df, m)
    st.subheader("Dataset preview")
    st.dataframe(df.head(10), hide_index=True)

elif page == "Data Exploration":
    st.subheader("Column information")
    st.dataframe(pd.DataFrame({"type": df.dtypes.astype(str), "missing": df.isna().sum(),
                               "missing %": 100 * df.isna().mean(), "unique": df.nunique()}))
    a, b = st.columns(2)
    a.subheader("Data type distribution")
    a.dataframe(df.dtypes.astype(str).value_counts())
    b.subheader("Duplicates")
    b.metric("Exact duplicate rows in the original file", f"{int(raw.duplicated().sum()):,}")
    st.subheader("Cleaning log (whole file)")
    st.markdown("\n".join(f"- {x}" for x in log))
    st.subheader("Numerical summary")
    st.dataframe(df[t["num"]].describe().T)
    st.subheader("Categorical summary")
    for c in t["cat"]:
        with st.expander(charts.nice(c)):
            st.dataframe(df[c].value_counts())
    st.subheader("Outliers (1.5 x IQR)")
    st.dataframe(outlier_table(df, t["num"]), hide_index=True)

elif page == "Statistical Analysis":
    d = df[t["num"]]
    q1, q3 = d.quantile(.25), d.quantile(.75)
    stats = pd.DataFrame({"mean": d.mean(), "median": d.median(), "mode": d.mode().iloc[0], "std dev": d.std(),
                          "variance": d.var(), "min": d.min(), "Q1": q1, "Q3": q3, "max": d.max(), "IQR": q3 - q1, "skew": d.skew()})
    st.dataframe(stats.T)
    st.markdown("""- **Mean** is the average; **median** is the middle value; **mode** is the most common (the smallest if tied).
- **Standard deviation** and **variance** show how spread out values are.
- **Q1, Q3 and IQR** describe the middle half of the data.
- **Skew** above 0 means a longer tail of large values.""")
    st.download_button("Download statistics CSV", csv(stats, True), "statistics.csv", "text/csv")
    grid(["Histogram", "Box plot"], df, m)

elif page == "Data Visualizations":
    names = st.multiselect("Charts to show", list(charts.CHARTS), default=list(charts.CHARTS))
    with st.spinner("Drawing charts..."):
        grid(names, df, m)

elif page == "Correlation Analysis":
    show("Heatmap", df, m)
    st.dataframe(df[t["num"]].corr())
    st.info("r near +1 or -1 means a strong straight-line relationship; near 0 means little. "
            "If total is calculated from quantity and price, its correlation with them is expected.")
    show("Scatter plot", df, m)

elif page == "Dataset Explorer":
    cols = st.multiselect("Columns", list(df.columns), default=list(df.columns)) or list(df.columns)
    a, b, c = st.columns(3)
    by = a.selectbox("Sort by", cols)
    ascending = b.radio("Order", ["Ascending", "Descending"], horizontal=True) == "Ascending"
    rows = c.selectbox("Rows", [10, 25, 50, 100, 500])
    view = search(df[cols], st.text_input("Search this table")).sort_values(by, ascending=ascending)
    st.caption(f"{len(view):,} matching records")
    st.dataframe(view.head(rows), hide_index=True)
    st.download_button("Download filtered CSV", csv(view), "filtered_data.csv", "text/csv")

elif page == "Insights & Findings":
    for title, result, why in findings(df, m):
        with st.container(border=True):
            st.subheader(title)
            st.markdown(f"**{result}**")
            st.write(why)

else:
    st.markdown(f"""### About project
**Title:** EmanInsights: exploratory data analysis dashboard

**Objective:** clean, explore and present order data through linked filters and charts.

**Technologies:** Python, Pandas, NumPy, Matplotlib, Seaborn, Streamlit, CSS.

**Dataset:** `{filename}`, {len(data):,} rows and {data.shape[1]} columns. Source and license: to be supplied.

**Method:** inspect, clean, describe, detect outliers, visualise, interpret.

**Scope:** descriptive analysis only; no forecasting or causal claims.""")

st.markdown('<div class="foot">EmanInsights · Eman Fatima · Exploratory Data Analysis · Instructor: Ali Hassan Sherazi</div>', unsafe_allow_html=True)
