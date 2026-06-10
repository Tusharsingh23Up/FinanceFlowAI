"""
what_if_analysis.py
===================

This module defines functions to perform simple what‑if scenario analysis on finance data.  It
allows the user to explore how changes to revenue and expense affect profit and margin.
The analysis operates on aggregate metrics rather than modifying the underlying dataset.
"""

from __future__ import annotations

from typing import Dict

import pandas as pd

def simulate_scenarios(
    df: pd.DataFrame,
    revenue_change_pct: float = 0.0,
    expense_change_pct: float = 0.0,
    ) -> Dict[str, float]:
    """Compute new financial metrics under hypothetical percentage changes.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned finance data with ``Revenue`` and ``Expense`` columns.
    revenue_change_pct : float, optional
        Percentage change to apply to total revenue (e.g. ``0.10`` for +10%).  Defaults to 0.
    expense_change_pct : float, optional
        Percentage change to apply to total expense (e.g. ``-0.05`` for -5%).  Defaults to 0.

    Returns
    -------
    dict
        Dictionary with new and original total revenue/expense, profit and profit margin.
    """
    if df.empty:
        return {
            "base_revenue": 0.0,
            "base_expense": 0.0,
            "base_profit": 0.0,
            "base_margin": 0.0,
            "new_revenue": 0.0,
            "new_expense": 0.0,
            "new_profit": 0.0,
            "new_margin": 0.0,
        }
    base_revenue = df["Revenue"].sum()
    base_expense = df["Expense"].sum()
    base_profit = base_revenue - base_expense
    base_margin = (base_profit / base_revenue) * 100 if base_revenue != 0 else 0.0

    new_revenue = base_revenue * (1 + revenue_change_pct)
    new_expense = base_expense * (1 + expense_change_pct)
    new_profit = new_revenue - new_expense
    new_margin = (new_profit / new_revenue) * 100 if new_revenue != 0 else 0.0

    return {
        "base_revenue": float(base_revenue),
        "base_expense": float(base_expense),
        "base_profit": float(base_profit),
        "base_margin": float(base_margin),
        "new_revenue": float(new_revenue),
        "new_expense": float(new_expense),
        "new_profit": float(new_profit),
        "new_margin": float(new_margin),
    }
