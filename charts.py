"""The ten required charts (Matplotlib and Seaborn)."""
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

MAROON, TAN, BROWN, CREAM, PAPER = "#630008", "#B4957F", "#5B4636", "#EBDAC7", "#F9F4EC"
PALETTE = [MAROON, TAN, BROWN, "#8B6F55", "#9C4A50", "#D2BBA5", "#3B2620"]
sns.set_theme(style="whitegrid", rc={"figure.facecolor": PAPER, "axes.facecolor": PAPER,
    "grid.color": "#E3D5C3", "text.color": "#3B2620", "axes.labelcolor": "#3B2620", "font.size": 11})
SHORT = FuncFormatter(lambda v, _: f"{v/1e9:.1f}B" if abs(v) >= 1e9 else f"{v/1e6:.1f}M" if abs(v) >= 1e6 else f"{v:,.0f}")

def nice(c):
    return c.replace("_pkr", " (PKR)").replace("_", " ").title()

def _fig(title, x, y):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.set_title(title, color=MAROON, fontweight="bold", pad=12)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    return fig, ax

def _series(df, date, value):
    """Monthly totals, or totals over 20 row blocks when there is no date."""
    if date:
        return df.groupby(df[date].dt.to_period("M").dt.to_timestamp())[value].sum(), "Month"
    size = max(len(df) // 20, 1)
    return df[value].groupby([i // size for i in range(len(df))]).sum(), "Row block (file order)"

def pie(df, m):
    s = df[m["cat2"]].value_counts()
    fig, ax = _fig(f"Share of records by {nice(m['cat2'])}", "Category share", "Proportion")
    wedges, _, texts = ax.pie(s, autopct="%1.1f%%", colors=PALETTE, startangle=90, wedgeprops={"edgecolor": PAPER})
    plt.setp(texts, color="white", fontweight="bold")
    ax.legend(wedges, s.index, title=nice(m["cat2"]), loc="center left", bbox_to_anchor=(1, .5))
    return fig

def histogram(df, m):
    c = m["num"]
    fig, ax = _fig(f"Distribution of {nice(c)}", nice(c), "Records")
    sns.histplot(df[c], bins=30, color=MAROON, ax=ax)
    ax.xaxis.set_major_formatter(SHORT)
    return fig

def line(df, m):
    s, x = _series(df, m["date"], m["num"])
    fig, ax = _fig(f"{nice(m['num'])} trend", x, nice(m["num"]))
    ax.plot(s.index, s.values, color=MAROON, marker="o", ms=4)
    ax.yaxis.set_major_formatter(SHORT)
    ax.set_ylim(bottom=0)
    fig.autofmt_xdate()
    return fig

def bar(df, m):
    s = df.groupby(m["cat"])[m["num"]].sum().sort_values(ascending=False)
    fig, ax = _fig(f"Total {nice(m['num'])} by {nice(m['cat'])}", nice(m["cat"]), "Total")
    ax.bar(s.index.astype(str), s.values, color=MAROON)
    ax.yaxis.set_major_formatter(SHORT)
    ax.tick_params(axis="x", rotation=30)
    return fig

def scatter(df, m):
    d = df.sample(min(len(df), 3000), random_state=1)
    fig, ax = _fig(f"{nice(m['num2'])} vs {nice(m['num'])} ({len(d):,} points)", nice(m["num2"]), nice(m["num"]))
    sns.scatterplot(data=d, x=m["num2"], y=m["num"], s=10, color=MAROON, alpha=.4, ax=ax)
    ax.xaxis.set_major_formatter(SHORT)
    ax.yaxis.set_major_formatter(SHORT)
    return fig

def box(df, m):
    fig, ax = _fig(f"{nice(m['num'])} spread by {nice(m['cat'])}", nice(m["cat"]), nice(m["num"]))
    sns.boxplot(data=df, x=m["cat"], y=m["num"], color=TAN, ax=ax, fliersize=1)
    ax.yaxis.set_major_formatter(SHORT)
    ax.tick_params(axis="x", rotation=30)
    return fig

def heatmap(df, m):
    fig, ax = _fig("Correlation matrix", "Feature", "Feature")
    cmap = LinearSegmentedColormap.from_list("brand", [TAN, PAPER, MAROON])
    sns.heatmap(df[m["nums"]].corr(), annot=True, fmt=".2f", cmap=cmap, vmin=-1, vmax=1,
                cbar_kws={"label": "Pearson r"}, ax=ax)
    return fig

def area(df, m):
    s, x = _series(df, m["date"], m["num"])
    s = s.cumsum()
    fig, ax = _fig(f"Cumulative {nice(m['num'])}", x, "Running total")
    ax.fill_between(s.index, s.values, color=TAN, alpha=.6)
    ax.plot(s.index, s.values, color=MAROON)
    ax.yaxis.set_major_formatter(SHORT)
    ax.set_ylim(bottom=0)
    fig.autofmt_xdate()
    return fig

def count(df, m):
    c = m["cat3"]
    fig, ax = _fig(f"Record count by {nice(c)}", nice(c), "Records")
    sns.countplot(data=df, x=c, order=df[c].value_counts().index, color=BROWN, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return fig

def violin(df, m):
    fig, ax = _fig(f"{nice(m['num2'])} density by {nice(m['cat3'])}", nice(m["cat3"]), nice(m["num2"]))
    sns.violinplot(data=df, x=m["cat3"], y=m["num2"], color=TAN, cut=0, ax=ax)
    ax.yaxis.set_major_formatter(SHORT)
    return fig

CHARTS = {"Pie chart": pie, "Histogram": histogram, "Line chart": line, "Bar chart": bar,
          "Scatter plot": scatter, "Box plot": box, "Heatmap": heatmap, "Area chart": area,
          "Count plot": count, "Violin plot": violin}

def to_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()

def mapping(df, t):
    """Pick columns automatically. Needs one numeric and one categorical column."""
    nums, cats = t["num"], t["cat"]
    main = next((c for c in nums if "total" in c.lower()), nums[-1])
    pick = lambda name, i: name if name in cats else cats[i % len(cats)]
    return {"num": main, "num2": next((c for c in nums if "price" in c.lower() and c != main), nums[0]),
            "nums": nums, "date": t["date"][0] if t["date"] else None,
            "cat": pick("product", 0), "cat2": pick("status", 1), "cat3": pick("city", 2)}
