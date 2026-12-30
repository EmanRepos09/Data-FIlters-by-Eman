"""Loading, cleaning and column detection (works with any similar CSV)."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"

def column_types(df):
    """Group columns into date, numeric, categorical and free-text."""
    t = {"date": [], "num": [], "cat": [], "text": []}
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_datetime64_any_dtype(s):
            t["date"].append(c)
        elif pd.api.types.is_numeric_dtype(s):
            is_id = c.lower() == "id" or c.lower().endswith("_id")
            t["text" if is_id else "num"].append(c)
        else:
            t["cat" if s.nunique() <= 50 else "text"].append(c)
    return t

def outlier_table(df, cols):
    """IQR rule. Outliers are reported, never deleted."""
    rows = []
    for c in cols:
        q1, q3 = df[c].quantile([.25, .75])
        lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        n = int(((df[c] < lo) | (df[c] > hi)).sum())
        rows.append((c, lo, hi, n, 100 * n / max(len(df), 1)))
    return pd.DataFrame(rows, columns=["column", "lower limit", "upper limit", "outliers", "percent"])

def clean(raw):
    """Return (clean_df, log). The input frame is not modified."""
    df, log = raw.copy(), []
    for c in df.select_dtypes(exclude="number").columns:
        s = df[c].astype("string").str.strip().replace("", pd.NA)
        if s.nunique() <= 50:
            s = s.str.title()
        changed = int((s.fillna("") != df[c].astype("string").fillna("")).sum())
        if changed:
            log.append(f"{c}: standardised spacing/capitals in {changed:,} cells.")
        df[c] = s.astype(object).where(s.notna(), np.nan)
        if "date" in c.lower():
            parsed = pd.to_datetime(df[c], errors="coerce")
            bad = int(parsed.isna().sum() - df[c].isna().sum())
            df[c] = parsed
            log.append(f"{c}: converted to datetime ({bad} invalid values).")
    missing = int(df.isna().sum().sum())
    for c in df.columns[df.isna().any()]:
        if pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].fillna(df[c].median())
        elif not pd.api.types.is_datetime64_any_dtype(df[c]):
            df[c] = df[c].fillna("Unknown")
    log.append(f"Missing values found: {missing:,} (numbers get the median, text gets 'Unknown').")
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    log.append(f"Exact duplicate rows removed: {before - len(df):,}.")
    ids = [c for c in df.columns if c.lower() == "id"]
    if ids:
        repeat = int(df.drop(columns=ids).duplicated().sum())
        log.append(f"Rows identical apart from id: {repeat:,} (reported, kept).")
    for c in column_types(df)["num"]:
        log.append(f"{c}: {int((df[c] < 0).sum())} negative values.")
    if {"quantity", "unit_price_pkr", "total_pkr"} <= set(df.columns):
        bad = int((df.quantity * df.unit_price_pkr != df.total_pkr).sum())
        log.append(f"total_pkr check against quantity x unit price: {bad:,} mismatches.")
    return df, log

def load():
    files = sorted(DATA_DIR.glob("*.csv"))
    if not files:
        raise FileNotFoundError("Put a CSV file inside the data/ folder.")
    raw = pd.read_csv(files[0])
    df, log = clean(raw)
    return raw, df, log, files[0].name
