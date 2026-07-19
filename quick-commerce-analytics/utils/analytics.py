import pandas as pd


def apply_filters(df, store, category):
    out = df.copy()
    if store != "All":
        out = out[out["Store_Name"] == store]
    if category != "All":
        out = out[out["Category"] == category]
    return out


def period_delta(df, date_col, value_col, agg="sum", window_days=30):
    """Compares the most recent `window_days` window vs the one before it."""
    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col])
    max_date = d[date_col].max()

    recent_start = max_date - pd.Timedelta(days=window_days)
    prior_start = max_date - pd.Timedelta(days=window_days * 2)

    recent = d[d[date_col] > recent_start]
    prior = d[(d[date_col] > prior_start) & (d[date_col] <= recent_start)]

    def _agg(frame):
        if agg == "sum":
            return frame[value_col].sum()
        if agg == "count":
            return frame[value_col].nunique()
        if agg == "mean":
            return frame[value_col].mean()
        return 0

    recent_val = _agg(recent)
    prior_val = _agg(prior)

    if prior_val == 0:
        return recent_val, 0.0
    pct = ((recent_val - prior_val) / prior_val) * 100
    return recent_val, pct
