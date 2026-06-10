# Inventory Demand Forecasting System

This project gives small retailers a simple way to see product demand, figure out reorder quantities, and create purchase recommendations.

## What’s Included

- **Documentation** — easy-to-follow analysis, design, development, testing, and evaluation notes.
- **System** — a Python desktop app that forecasts inventory demand using past sales data.
- **Presentation** — a browser-based slide deck that explains how the system works and what it offers.

## Technology Stack

- Python 3.x
- `tkinter` for the user interface
- `pandas` for handling CSV data
- `scikit-learn` for a simple demand forecast model

## How to Run It

1. Activate your Python environment.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
python src/inventory_forecast_app.py
```

4. Load the sample sales data from `data/sample_sales_data.csv` or use your own inventory CSV.

## Files in This Project

- `src/inventory_forecast_app.py` — the main app.
- `data/sample_sales_data.csv` — sample sales data to try out.
- `docs/` — the project documentation.
- `presentation/presentation.html` — presentation slides.
- `requirements.txt` — Python packages needed to run the app.
