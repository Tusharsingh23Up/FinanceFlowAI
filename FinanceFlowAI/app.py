"""
Streamlit application entry point for FinanceFlow AI.

This script orchestrates the user interface using Streamlit and calls into the various
modules in the ``src`` package to perform data cleaning, KPI calculation, anomaly detection,
forecasting, what‑if simulation and business insight generation.

To run the app locally, install the dependencies listed in ``requirements.txt`` and execute:

    streamlit run app.py

The app creates an SQLite database in ``database/finance.db`` for persistent storage of
uploaded and cleaned data.
"""

from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_cleaning import load_and_clean_data
from src.kpi_calculator import calculate_kpis
from src.forecasting import forecast_dataframe
from src.anomaly_detection import detect_anomalies
from src.what_if_analysis import simulate_scenarios
from src.insights_generator import generate_insights

# Configure Streamlit page
st.set_page_config(
    page_title="FinanceFlow AI",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 FinanceFlow AI – Business Finance Analytics & Forecasting")
st.markdown(
    """
This application enables you to upload your company's revenue and expense data, clean and
store it, compute financial KPIs, detect anomalies, forecast future performance, perform
what‑if scenario analysis and generate narrative business insights.

To begin, upload a CSV file with at least **Date**, **Revenue** and **Expense** columns.  Optional
columns include **Category**, **Region** and **Product**.  A sample dataset is available in the
``data`` folder of this repository.
"""
)

@st.cache_data(show_spinner=False)
def load_data(file) -> pd.DataFrame:
    # Save uploaded file to a temporary location and clean
    temp_path = os.path.join("data", "uploaded_temp.csv")
    with open(temp_path, "wb") as f:
        f.write(file.getbuffer())
    db_path = os.path.join("database", "finance.db")
    cleaned_df = load_and_clean_data(temp_path, db_path=db_path)
    os.remove(temp_path)
    return cleaned_df


# Sidebar for file upload
st.sidebar.header("1. Upload Data")
uploaded_file = st.sidebar.file_uploader(
    "Upload CSV File", type=["csv"], help="CSV must contain Date, Revenue and Expense columns"
)

if uploaded_file is not None:
    with st.spinner("Loading and cleaning data..."):
        try:
            data = load_data(uploaded_file)
            st.success(f"Loaded {len(data)} rows after cleaning.")
        except Exception as e:
            st.error(f"Error processing file: {e}")
            data = pd.DataFrame()
else:
    data = pd.DataFrame()

# If data is loaded, display tabs for analysis
if not data.empty:
    # Compute KPIs
    kpis = calculate_kpis(data)
    anomalies_df = detect_anomalies(data)
    try:
        forecasts = forecast_dataframe(data, periods=6)
    except Exception:
        forecasts = {}

    # Display metrics in columns
    st.header("Key Performance Indicators (KPIs)")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"₹{kpis['total_revenue']:,.0f}")
    col2.metric("Total Expense", f"₹{kpis['total_expense']:,.0f}")
    col3.metric("Net Profit", f"₹{kpis['net_profit']:,.0f}")
    col4.metric("Profit Margin", f"{kpis['profit_margin']:.1f}%")

    col5, col6 = st.columns(2)
    col5.metric("Avg Monthly Revenue", f"₹{kpis['average_monthly_revenue']:,.0f}")
    col6.metric("Avg Monthly Growth", f"{kpis['monthly_growth_rate']:.1f}%")

    # Chart for Revenue, Expense and Profit over time
    st.subheader("Revenue, Expense and Profit over Time")
    chart_df = data.copy()
    chart_df["Date"] = pd.to_datetime(chart_df["Date"])
    monthly = chart_df.resample("MS", on="Date").agg({"Revenue": "sum", "Expense": "sum"})
    monthly["Profit"] = monthly["Revenue"] - monthly["Expense"]
    monthly = monthly.reset_index().melt(id_vars="Date", value_vars=["Revenue", "Expense", "Profit"], var_name="Metric", value_name="Value")
    line_fig = px.line(monthly, x="Date", y="Value", color="Metric", markers=True)
    line_fig.update_layout(height=400, showlegend=True, xaxis_title="Date", yaxis_title="Amount")
    st.plotly_chart(line_fig, use_container_width=True)

    # Display top products/regions if available
    if not kpis["top_products"].empty:
        st.subheader("Top Products by Revenue")
        st.dataframe(kpis["top_products"].head(10), use_container_width=True)
    if not kpis["top_regions"].empty:
        st.subheader("Top Regions by Revenue")
        st.dataframe(kpis["top_regions"].head(10), use_container_width=True)

    # Forecast plots
    if forecasts:
        st.subheader("Forecasts for the Next 6 Months")
        for metric, series in forecasts.items():
            fig = px.line(x=series.index, y=series.values, markers=True, title=f"Forecasted {metric}")
            fig.update_layout(xaxis_title="Date", yaxis_title=f"{metric}")
            st.plotly_chart(fig, use_container_width=True)

    # Anomalies table
    if not anomalies_df.empty:
        st.subheader("Detected Anomalies")
        st.warning("Review the anomalous months below for unusual spikes or drops in performance.")
        anomalies_df_display = anomalies_df.copy()
        anomalies_df_display["Date"] = anomalies_df_display["Date"].dt.strftime("%Y-%m")
        st.dataframe(anomalies_df_display, use_container_width=True)

    # What-if simulation
    st.header("What‑If Analysis")
    st.write("Adjust the sliders to simulate changes in revenue and expense.")
    col_a, col_b = st.columns(2)
    revenue_pct = col_a.slider("Revenue Change (%)", min_value=-50, max_value=50, value=0, step=1) / 100
    expense_pct = col_b.slider("Expense Change (%)", min_value=-50, max_value=50, value=0, step=1) / 100
    scenario = simulate_scenarios(data, revenue_change_pct=revenue_pct, expense_change_pct=expense_pct)
    st.markdown(f"**Base Profit:** ₹{scenario['base_profit']:,.0f} (Margin {scenario['base_margin']:.1f}%)")
    st.markdown(f"**New Profit:** ₹{scenario['new_profit']:,.0f} (Margin {scenario['new_margin']:.1f}%)")
    profit_change = scenario['new_profit'] - scenario['base_profit']
    st.markdown(f"**Change in Profit:** ₹{profit_change:,.0f}")

    # Generate insights
    st.header("Automated Business Insights")
    insights_text = generate_insights(kpis, anomalies_df, forecasts)
    st.markdown(insights_text)
else:
    st.info("Awaiting CSV upload. Please upload a finance dataset to begin.")