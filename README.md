# Inventory Analytics Dashboard

This project analyzes inventory management using **FIFO**, **FSN**, and **EOQ** concepts.
It provides a clean Streamlit dashboard to track inventory KPIs, daily movement trends,
SKU consumption, and compute EOQ/Reorder Point with simple what‑if inputs.

---

## Problem Statement / Objective
Managing inventory efficiently is critical for reducing carrying costs, avoiding stockouts,
and ensuring smooth operations. Traditional spreadsheet tracking makes it difficult to
quickly visualize stock health, calculate optimal reorder levels, and analyze SKU performance.

**Objective:** Build an interactive dashboard that integrates inventory data and applies
operations research techniques (FIFO, FSN, EOQ) to support data-driven decisions.

---

## Solution
- Designed a **Streamlit web dashboard** that ingests product and transaction data
- Implemented **KPIs**: stock value, inventory turns, stockout rate, service level
- Built **visualizations**:
  - Daily inflow/outflow trends
  - Consumption by SKU
- Added **EOQ & Reorder Point calculator** with what-if parameters
- Modularized the code (`utils/data.py`) for data validation and calculations
- Dark-themed UI for clean presentation

---

## Impact
- 📉 Reduced reliance on static Excel sheets  
- ⏱ Faster decision-making with real-time visuals  
- 📦 Identified **slow-moving vs fast-moving stock** for better SKU management  
- 🧮 Automated EOQ & reorder calculations → supported cost-optimal order sizing  
- 🎯 Improved ability to set reorder thresholds and avoid stockouts

---

## Data
Place your **real CSV files** in the `data/` folder with these columns:

**products.csv**
- `sku`, `name`, `unit_cost`, `demand_per_day`, `lead_time_days`, `holding_rate`, `ordering_cost`, `demand_std`

**transactions.csv**
- `date`, `sku`, `type` (`in`/`out`), `quantity`

> If your column names differ, you can map them in `utils/data.py`.

---

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
