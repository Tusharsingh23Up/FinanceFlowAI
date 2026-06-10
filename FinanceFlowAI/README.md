# FinanceFlow AI — Business Finance Analytics & Forecasting App

FinanceFlow AI is an end‑to‑end finance analytics application built with **Streamlit** and **Python**.  The app lets a business upload its revenue/expense data, automatically clean and validate that data, store it in a local database, calculate key performance indicators (KPIs), detect anomalies, forecast future cashflows, perform what‑if simulations, and generate written insights.  The goal is to go beyond static dashboards and provide an interactive, enterprise‑grade analytics tool that demonstrates data science, finance and software engineering skills suitable for an MNC‑level portfolio project.

## 🔧 Key features

1. **Upload & data validation** — Accepts CSV files with date, revenue, expense and optional categorical columns, automatically checks for required fields, parses dates and reports invalid rows.
2. **Automated data cleaning** — Fixes missing values, removes duplicate rows, normalises categories, handles negative/zero values and writes the cleaned data into a SQLite database.
3. **KPI dashboard** — Calculates total revenue, total expense, net profit, margin, monthly growth, top products/regions and other business metrics with interactive charts (built with Plotly).
4. **Time‑series forecasting** — Uses classical models (ARIMA via `statsmodels`) and linear regression to forecast revenue, expenses and profit for the next few periods.  Users can choose the forecasting horizon and view confidence intervals.
5. **Anomaly detection** — Highlights unusual changes in revenue or expenses using z‑scores and inter‑quartile range rules.  Alerts are displayed in the UI to draw attention to potential issues.
6. **What‑if simulator** — Provides sliders for percentage changes in revenue, expenses and pricing.  The simulator instantly recalculates projected profit and plots the results, letting users explore different business scenarios.
7. **Automatic business insights** — Generates narrative summaries of the dataset, calling out important trends (e.g. the top‑growing region, products with low margins or months with negative profit) using simple rule‑based natural language generation.
8. **Persistent storage** — The cleaned dataset and computed KPIs are stored in an SQLite database.  Subsequent uploads of new data append to the existing tables, enabling longitudinal analysis.
9. **Modular codebase** — All logic is encapsulated into separate modules in the `src/` directory, making the code easy to read, test and extend.  The Streamlit front‑end lives in `app.py` and calls into these modules.

## 📁 Project structure

```
FinanceFlowAI/
├── app.py                    # Streamlit application entry point
├── requirements.txt          # Python dependencies
├── README.md                 # Project overview and instructions
├── data/
│   └── sample_finance_data.csv  # Example dataset to get you started
├── database/
│   └── finance.db             # SQLite database created at runtime (initially empty)
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py      # Functions for cleaning and validating uploaded data
│   ├── kpi_calculator.py     # Functions to compute business KPIs
│   ├── forecasting.py        # Time‑series forecasting using ARIMA and regression
│   ├── anomaly_detection.py  # Outlier/anomaly detection helpers
│   ├── what_if_analysis.py   # Scenario simulation functions
│   └── insights_generator.py # Rule‑based business insight generator
├── assets/
│   └── screenshots/          # Place screenshots of your app here
└── reports/
    └── sample_report.pdf     # Placeholder for generated reports (optional)
```

## 🚀 Running the app locally

To get started quickly on your own machine, clone this repository and install the dependencies.  You can then run the Streamlit app and explore the finance analytics tool with the provided sample dataset.

```bash
# clone the repository (or download the folder and enter it)
git clone https://github.com/yourusername/FinanceFlowAI.git
cd FinanceFlowAI

# create a virtual environment (optional but recommended)
python3 -m venv .venv
source .venv/bin/activate

# install the Python dependencies
pip install -r requirements.txt

# launch the Streamlit web app
streamlit run app.py
```

The first time you upload data, the app will create a new SQLite database in the `database/` folder.  You can upload the sample file (`data/sample_finance_data.csv`) or use your own CSV file with the required columns (see below).

## 📄 Dataset format

The application expects a CSV file with at least the following columns:

| Column     | Description                                      |
|------------|--------------------------------------------------|
| **Date**   | Transaction date (yyyy-mm-dd)                    |
| **Revenue**| Revenue amount (non‑negative numeric)            |
| **Expense**| Expense amount (non‑negative numeric)            |
| Category   | Optional: product or cost category (string)      |
| Region     | Optional: sales region or business unit (string) |
| Product    | Optional: product name (string)                  |

Additional columns are tolerated but ignored for the core analysis.  Rows with missing or malformed data are logged and skipped during cleaning.  Negative revenue or expense values are treated as outliers and optionally removed.

## 🔮 Future improvements

* Add advanced forecasting models (Prophet, LSTM, Facebook Neural Prophet) for improved accuracy.
* Integrate with cloud databases (PostgreSQL, BigQuery) for scalable storage and multi‑user access.
* Enhance anomaly detection using more sophisticated methods (IsolationForest, RobustScaler).
* Incorporate user authentication and multi‑tenant support for SaaS deployments.
* Provide PDF/Excel report export with charts and narrative insights.

## 🧑‍💻 Contributing

Contributions are welcome!  Feel free to open issues for feature requests or bug reports.  Pull requests with improvements, refactoring or new modules are greatly appreciated.

## 📜 License

This project is licensed under the MIT License.  See the `LICENSE` file for details.