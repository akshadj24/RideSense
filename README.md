# RideSense — Ride-Sharing Analytics & Demand Forecasting

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white) ![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black) ![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?logo=scikitlearn&logoColor=white)

## Overview

RideSense is an end-to-end ride-sharing analytics and demand forecasting project built to transform 150,000 NCR ride-booking records into actionable business insights. It combines data preprocessing, SQL analysis, interactive business intelligence and machine learning to analyze ride performance, revenue, cancellations, vehicle performance and future booking demand.

## Business Objectives

- Monitor booking volume, completion rates, cancellations and revenue.
- Identify peak demand hours and booking trends.
- Analyze customer and driver cancellation reasons.
- Compare performance across vehicle categories.
- Forecast hourly ride demand for the next seven days.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python, Pandas, NumPy | Data cleaning and feature engineering |
| Matplotlib, Seaborn | Exploratory data analysis |
| MySQL, SQL | Data storage and business analysis |
| Scikit-learn | Random Forest demand forecasting |
| Power BI, DAX, ODBC | Interactive dashboards and database connectivity |
| Jupyter Notebook | Analysis and experimentation |

## Project Architecture

```mermaid
flowchart TD
    A[Ride Booking Dataset] --> B[Python Data Cleaning]
    B --> C[MySQL Database]
    C --> D[SQL Business Analysis]
    B --> E[Hourly Demand Aggregation]
    E --> F[Random Forest Model]
    F --> G[Model Evaluation and 7-Day Forecast]
    D --> H[Power BI Dashboard]
    G --> H
```

## Dashboard Showcase

### 1. Executive Overview

Provides a high-level view of total bookings, completed rides, completion and cancellation rates, revenue and monthly booking trends.

![Executive Overview](screenshots/executive_overview.png)

### 2. Ride Performance

Explores hourly demand, peak booking hours, ride distance, completion rates and operational performance.

![Ride Performance](screenshots/ride_performance.png)

### 3. Vehicle Performance

Analyzes vehicle-level performance, payment methods, revenue and customer versus driver cancellations.

![Vehicle Performance](screenshots/vehicle_performance.png)

### 4. Trend & Analysis — Demand Forecasting

Visualizes hourly and daily predicted demand, peak demand hours and forecasting model performance.

![Demand Forecasting](screenshots/demand_forecasting.png)

## Key Business Insights

| Metric | Result |
|---|---:|
| Total bookings | 150,000 |
| Completed rides | 93,000 |
| Completion rate | 62% |
| Customer and driver cancellations | 37,500 |
| Customer and driver cancellation rate | 25% |
| Completed ride revenue | 47.26 million |
| Peak booking hour | 18:00 |

## Machine Learning — Demand Forecasting

The forecasting pipeline aggregates ride bookings into hourly demand observations and uses a Random Forest model to predict short-term booking demand. A weekly seasonal baseline is used for comparison.

### Model Evaluation

| Model | MAE | RMSE |
|---|---:|---:|
| Weekly seasonal baseline | 4.392 | 5.835 |
| Random Forest | **3.246** | **4.252** |
| Error reduction | **26.1%** | **27.1%** |

Lower MAE and RMSE indicate better predictive performance. Random Forest outperformed the weekly baseline on both reported metrics.

### Seven-Day Forecast

| Metric | Result |
|---|---|
| Forecast period | 31 Dec 2024 – 6 Jan 2025 |
| Forecast horizon | 168 hours |
| Total predicted bookings | 2,872 |
| Minimum hourly prediction | 3 |
| Maximum hourly prediction | 36 |
| Peak demand hour | 18:00 |

These are model predictions for the specified historical forecast window, not live demand estimates.

## Repository Structure

```text
RideSense/
├── Dashboard/          # Power BI report
├── Data/               # Dataset and processed data (if redistribution is permitted)
├── Models/             # Trained forecasting model
├── Notebooks/          # EDA and experimentation
├── sql/                # SQL analysis
├── scripts/
│   ├── import_to_mysql.py
│   ├── prepare_hourly_demand.py
│   ├── train_demand_model.py
│   └── evaluate_model.py
├── screenshots/        # Dashboard previews
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python
- MySQL Server and MySQL ODBC driver
- Power BI Desktop
- Access to the original ride-booking dataset

### Installation

Clone the repository using its GitHub clone URL, open the project directory and run:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Run the Pipeline

1. Obtain the source dataset and place it in the expected data directory.
2. Configure local MySQL credentials and database connectivity. Never commit passwords.
3. Run the preprocessing notebooks as required.
4. From the project root, run the scripts in order after configuring their input and output paths:

```bash
python scripts/import_to_mysql.py
python scripts/prepare_hourly_demand.py
python scripts/train_demand_model.py
python scripts/evaluate_model.py
```

5. Open the PBIX file in `Dashboard/`, configure the MySQL/ODBC connection and refresh the report.

## Limitations and Future Scope

- Forecasts are based on historical booking patterns and are not live predictions.
- External features such as weather, holidays and local events could be explored in future work.
- Future improvements could include automated data refresh, rolling forecast validation and real-time demand monitoring.

## Author

**Akshad Joshi** — Artificial Intelligence & Data Science Engineering Student

[LinkedIn](https://www.linkedin.com/in/akshad-joshi-9250b9292/)

---

*RideSense — Smarter Rides. Better Decisions.*
