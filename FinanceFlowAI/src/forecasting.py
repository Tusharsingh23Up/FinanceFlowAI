"""
forecasting.py
==============

This module contains helper functions to forecast future revenue, expense and profit using
time‑series models.  Forecasting helps businesses plan ahead by projecting future
cashflows based on historical data.

The implementation here uses a simple ARIMA model (via ``statsmodels``) with a fallback to
a linear regression when the ARIMA model fails or there are too few data points.  The
forecasts are computed on monthly aggregated time series derived from the input DataFrame.
"""

from __future__ import annotations

import warnings
from typing import Dict, Optional

import numpy as np
import pandas as pd

try:
    from statsmodels.tsa.arima.model import ARIMA
except ImportError:
    ARIMA = None  # type: ignore

try:
    from sklearn.linear_model import LinearRegression
except ImportError:
    LinearRegression = None  # type: ignore


def _forecast_series(series: pd.Series, periods: int = 6) -> pd.Series:
    """Forecast a univariate time series using ARIMA with fallback to linear regression.

    Parameters
    ----------
    series : pandas.Series
        Time series indexed by date, typically monthly aggregated revenue or expense.
    periods : int, optional
        Number of future periods to forecast.  Defaults to 6.

    Returns
    -------
    pandas.Series
        A series of length ``periods`` with forecasted values indexed by future dates.
    """
    # Drop NaNs and ensure datetime index
    series = series.dropna()
    if not isinstance(series.index, pd.DatetimeIndex):
        raise ValueError("Series index must be a DatetimeIndex")

    # Generate future index (monthly frequency)
    last_date = series.index.max()
    future_index = pd.date_range(last_date + pd.offsets.MonthBegin(), periods=periods, freq="MS")

    # Use ARIMA when available and there are enough data points
    if ARIMA is not None and len(series) >= 3:
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore")
                model = ARIMA(series, order=(1, 1, 1))
                model_fit = model.fit()
                forecast_values = model_fit.forecast(steps=periods)
                forecast_values.index = future_index
                return forecast_values
        except Exception:
            # Fallback to linear regression
            pass

    # Fallback to linear regression (requires sklearn)
    if LinearRegression is not None:
        # Create numeric representation of months for regression (0,1,2,...)
        x = np.arange(len(series)).reshape(-1, 1)
        y = series.values
        lr = LinearRegression()
        lr.fit(x, y)
        x_future = np.arange(len(series), len(series) + periods).reshape(-1, 1)
        y_future = lr.predict(x_future)
        return pd.Series(y_future, index=future_index)
    else:
        # As a last resort, extend the series with repeating last value
        last_value = series.iloc[-1] if not series.empty else 0
        return pd.Series([last_value] * periods, index=future_index)


def forecast_dataframe(
    df: pd.DataFrame,
    periods: int = 6,
    ) -> Dict[str, pd.Series]:
    """Forecast revenue, expense and profit for a given number of future months.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned finance data with ``Date``, ``Revenue`` and ``Expense`` columns.
    periods : int, optional
        Number of months into the future to forecast.  Defaults to 6.

    Returns
    -------
    dict
        A dictionary with keys ``'Revenue'``, ``'Expense'`` and ``'Profit'`` mapped to
        forecasted series.
    """
    if df.empty:
        raise ValueError("DataFrame is empty. Cannot forecast without data.")
    # Ensure Date is datetime and set monthly index
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    monthly = df.resample("MS", on="Date").agg({"Revenue": "sum", "Expense": "sum"})
    monthly["Profit"] = monthly["Revenue"] - monthly["Expense"]

    forecasts: Dict[str, pd.Series] = {}
    for col in ["Revenue", "Expense", "Profit"]:
        series = monthly[col]
        forecasts[col] = _forecast_series(series, periods=periods)
    return forecasts
