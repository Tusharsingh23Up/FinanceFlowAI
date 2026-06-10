"""
insights_generator.py
=====================

This module generates natural‑language business insights from calculated KPIs, anomaly reports
and forecast results.  The goal is to provide a concise narrative that highlights the most
important findings without requiring the user to interpret raw numbers.
"""

from __future__ import annotations

from typing import Dict, Optional

import numpy as np
import pandas as pd

def generate_insights(
    kpis: Dict[str, object],
    anomalies_df: Optional[pd.DataFrame] = None,
    forecasts: Optional[Dict[str, pd.Series]] = None,
    ) -> str:
    """Generate a textual summary of business insights.

    Parameters
    ----------
    kpis : dict
        Output from ``calculate_kpis`` containing revenue, profit and other metrics.
    anomalies_df : pandas.DataFrame, optional
        DataFrame of anomalies produced by ``detect_anomalies``.  May be ``None``.
    forecasts : dict, optional
        Forecast output from ``forecast_dataframe``.  May be ``None``.

    Returns
    -------
    str
        A multi‑sentence narrative highlighting key insights.
    """
    lines = []

    # Basic KPIs
    total_rev = kpis.get("total_revenue", 0.0)
    total_exp = kpis.get("total_expense", 0.0)
    net_profit = kpis.get("net_profit", 0.0)
    margin = kpis.get("profit_margin", 0.0)
    avg_rev = kpis.get("average_monthly_revenue", 0.0)
    growth = kpis.get("monthly_growth_rate", 0.0)

    lines.append(
        f"Total revenue over the period is ₹{total_rev:,.0f}, with total expenses of ₹{total_exp:,.0f}, "
        f"resulting in a net profit of ₹{net_profit:,.0f} and a profit margin of {margin:.1f}%. "
        f"Average monthly revenue is ₹{avg_rev:,.0f}, and the average monthly growth rate is {growth:.1f}%."
    )

    # Top product and region
    top_products = kpis.get("top_products")
    if isinstance(top_products, pd.DataFrame) and not top_products.empty:
        top_product = top_products.iloc[0]
        lines.append(
            f"The top‑selling product is {top_product['Product']} with total revenue of ₹{top_product['Revenue']:,.0f}."
        )
    top_regions = kpis.get("top_regions")
    if isinstance(top_regions, pd.DataFrame) and not top_regions.empty:
        top_region = top_regions.iloc[0]
        lines.append(
            f"The highest‑performing region is {top_region['Region']} contributing ₹{top_region['Revenue']:,.0f} in revenue."
        )

    # Anomalies
    if anomalies_df is not None and not anomalies_df.empty:
        anomaly_count = len(anomalies_df)
        lines.append(
            f"{anomaly_count} anomalies were detected across revenue and expense. "
            "Investigate these periods to understand unusual spikes or drops."
        )

    # Forecast insights
    if forecasts:
        # Compare first and last forecast values to determine trend
        for metric, series in forecasts.items():
            if series.empty:
                continue
            start_val = series.iloc[0]
            end_val = series.iloc[-1]
            direction = "increase" if end_val > start_val else "decrease" if end_val < start_val else "remain stable"
            lines.append(
                f"{metric} is forecast to {direction} over the next {len(series)} months, starting at "
                f"₹{start_val:,.0f} and ending at ₹{end_val:,.0f}."
            )

    return "\n".join(lines)
