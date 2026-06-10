"""
kpi_calculator.py
=================

This module provides functions for computing business key performance indicators (KPIs) from
a cleaned finance DataFrame.  KPIs summarise the financial health of a company and highlight
important trends.

The main function, :func:`calculate_kpis`, returns a dictionary of KPI values and some
supporting tables (e.g. revenue by product) for further analysis or visualisation.
"""

from __future__ import annotations

import pandas as pd

def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate various financial KPIs from a cleaned DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned finance data with at least ``Date``, ``Revenue`` and ``Expense`` columns.

    Returns
    -------
    dict
        A dictionary containing KPI names and values as well as supporting DataFrames.
    """
    if df.empty:
        return {
            "total_revenue": 0.0,
            "total_expense": 0.0,
            "net_profit": 0.0,
            "profit_margin": 0.0,
            "average_monthly_revenue": 0.0,
            "monthly_growth_rate": 0.0,
            "top_products": pd.DataFrame(columns=["Product", "Revenue"]),
            "top_regions": pd.DataFrame(columns=["Region", "Revenue"]),
        }

    # Ensure Date is datetime
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()

    # Basic aggregates
    total_revenue = df["Revenue"].sum()
    total_expense = df["Expense"].sum()
    net_profit = total_revenue - total_expense
    profit_margin = (net_profit / total_revenue) * 100 if total_revenue != 0 else 0.0

    # Monthly revenue for growth rate and average
    monthly = df.groupby("Month")["Revenue"].sum().sort_index()
    average_monthly_revenue = monthly.mean()
    if len(monthly) > 1:
        # Growth rate: percentage change between consecutive months, averaged
        growth_rates = monthly.pct_change().dropna()
        monthly_growth_rate = growth_rates.mean() * 100
    else:
        monthly_growth_rate = 0.0

    # Top products and regions by revenue
    if "Product" in df.columns:
        top_products = (
            df.groupby("Product")["Revenue"]
            .sum()
            .reset_index()
            .sort_values(by="Revenue", ascending=False)
        )
    else:
        top_products = pd.DataFrame(columns=["Product", "Revenue"])

    if "Region" in df.columns:
        top_regions = (
            df.groupby("Region")["Revenue"]
            .sum()
            .reset_index()
            .sort_values(by="Revenue", ascending=False)
        )
    else:
        top_regions = pd.DataFrame(columns=["Region", "Revenue"])

    return {
        "total_revenue": float(total_revenue),
        "total_expense": float(total_expense),
        "net_profit": float(net_profit),
        "profit_margin": float(profit_margin),
        "average_monthly_revenue": float(average_monthly_revenue),
        "monthly_growth_rate": float(monthly_growth_rate),
        "top_products": top_products,
        "top_regions": top_regions,
    }
