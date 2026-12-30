"""Findings calculated from the filtered data."""
from charts import nice
from data_processing import outlier_table

def findings(df, m):
    num, out = m["num"], []
    for c in dict.fromkeys([m["cat"], m["cat2"], m["cat3"]]):
        s = df[c].value_counts()
        out.append((f"Most frequent {nice(c).lower()}", f"{s.index[0]}: {s.iloc[0]:,} records ({s.iloc[0]/len(df):.1%})",
                    f"The smallest group is {s.index[-1]} with {s.iloc[-1]:,}."))
    g = df.groupby(m["cat"])[num].sum().sort_values(ascending=False)
    if g.sum():
        out.append((f"Top {nice(m['cat']).lower()} by value", f"{g.index[0]}: {g.iloc[0]:,.0f} ({g.iloc[0]/g.sum():.1%} of total)",
                    f"It is ahead of the lowest ({g.index[-1]}) by {g.iloc[0]-g.iloc[-1]:,.0f}."))
    mean, med = df[num].mean(), df[num].median()
    shape = "A few large orders pull the average up." if mean > med * 1.1 else "Average and middle value are close."
    out.append((f"Shape of {nice(num).lower()}", f"Mean {mean:,.0f}, median {med:,.0f}", shape))
    if len(m["nums"]) > 1 and len(df) > 2:
        c = df[m["nums"]].corr()
        pairs = {(a, b): c.loc[a, b] for i, a in enumerate(c) for b in c.columns[i+1:]}
        pairs = {k: v for k, v in pairs.items() if v == v}
        for label, f in (("Strongest positive link", max), ("Lowest correlation", min)):
            if pairs:
                (a, b), r = f(pairs.items(), key=lambda kv: kv[1])
                size = "strong" if abs(r) >= .6 else "moderate" if abs(r) >= .3 else "very weak"
                out.append((label, f"{nice(a)} and {nice(b)}: r = {r:.2f}", f"This is a {size} linear relationship. It does not prove cause."))
    o = outlier_table(df, [num]).iloc[0]
    out.append(("Unusually large or small values", f"{int(o.outliers):,} outliers ({o.percent:.1f}%)",
                "Found with the 1.5 x IQR rule. They are valid orders and are kept."))
    if m["date"]:
        s = df.groupby(df[m["date"]].dt.year)[num].sum()
        out.append(("Value by year", ", ".join(f"{y}: {v:,.0f}" for y, v in s.items()),
                    "Compare only years that cover the same number of months."))
    out.append(("Data completeness", f"{int(df.isna().sum().sum())} missing values after cleaning",
                "Every selected record has all fields."))
    return out
