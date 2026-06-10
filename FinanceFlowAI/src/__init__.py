"""
FinanceFlow AI package

This package contains modules for cleaning data, calculating key performance indicators, forecasting
financial metrics, anomaly detection, what‑if scenario analysis and generating business insights.
Each module encapsulates a specific concern to make the codebase modular and maintainable.
"""

from .data_cleaning import load_and_clean_data, clean_data
from .kpi_calculator import calculate_kpis
from .forecasting import forecast_dataframe
from .anomaly_detection import detect_anomalies
from .what_if_analysis import simulate_scenarios
from .insights_generator import generate_insights

__all__ = [
    "load_and_clean_data",
    "clean_data",
    "calculate_kpis",
    "forecast_dataframe",
    "detect_anomalies",
    "simulate_scenarios",
    "generate_insights",
]