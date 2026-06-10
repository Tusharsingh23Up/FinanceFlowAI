"""
anomaly_detection.py
====================

This module implements simple anomaly detection logic for financial time series.  Anomalies
are data points that deviate significantly from the overall pattern and may indicate
operational issues, errors or unusual business events.

The provided ``detect_anomalies`` function identifies anomalies in revenue and expense
aggregated monthly using both z‑scores and the inter‑quartile range (IQR) method.  The
results can be displayed in the UI to alert users to unusual behaviour.
"""

from __future__ import annotations

from typing import List, Dict

import numpy as np
import pandas as pd


def _zscore_outliers(series: pd.Series, threshold: float = 2.5) -> pd.Index:
    """Return index values of points with absolute z‑score greater than ``threshold``."""
    if series.empty:
        return pd.Index([])
    z_scores = (series - series.mean()) / series.std(ddof=0)
    return series.index[abs(z_scores) > threshold]


def _iqr_outliers(series: pd.Series, factor: float = 1.5) -> pd.Index:
    """Return index values of points outside the inter‑quartile range (IQR) bounds."""
    if series.empty:
        return pd.Index([])
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - factor * iqr
    upper_bound = q3 + factor * iqr
    return series.index[(series < lower_bound) | (series > upper_bound)]


def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Detect anomalies in monthly revenue and expense.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned finance data with ``Date``, ``Revenue`` and ``Expense`` columns.

    Returns
    -------
    pandas.DataFrame
        A DataFrame listing anomalous months with details of which metric was flagged and why.
    """
    if df.empty:
        return pd.DataFrame(columns=["Date", "Metric", "Value", "Method"])

    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    monthly = df.resample("MS", on="Date").agg({"Revenue": "sum", "Expense": "sum"})

    anomalies: List[Dict[str, object]] = []
    for metric in ["Revenue", "Expense"]:
        series = monthly[metric]
        # Z‑score method
        z_outliers = _zscore_outliers(series, threshold=2.5)
        for idx in z_outliers:
            anomalies.append({
                "Date": idx,
                "Metric": metric,
                "Value": series.loc[idx],
                "Method": "z-score",
            })
        # IQR method
        iqr_outliers = _iqr_outliers(series, factor=1.5)
        for idx in iqr_outliers:
            anomalies.append({
                "Date": idx,
                "Metric": metric,
                "Value": series.loc[idx],
                "Method": "iqr",
            })
    # Combine and drop duplicates
    anomalies_df = pd.DataFrame(anomalies)
    if not anomalies_df.empty:
        anomalies_df = anomalies_df.drop_duplicates(subset=["Date", "Metric", "Value"])
        anomalies_df = anomalies_df.sort_values(by=["Date", "Metric"]).reset_index(drop=True)
    return anomalies_df
