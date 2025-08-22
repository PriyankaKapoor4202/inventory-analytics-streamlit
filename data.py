import os
import pandas as pd
import numpy as np

EXPECTED_PRODUCTS = ["sku","name","unit_cost","demand_per_day","lead_time_days","holding_rate","ordering_cost"]
EXPECTED_TXN = ["date","sku","type","quantity"]

def ensure_expected_columns(df: pd.DataFrame, expected: list[str], kind: str):
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"{kind} file is missing columns: {missing}")

def load_data():
    prod_path = os.path.join("data","products.csv")
    txn_path  = os.path.join("data","transactions.csv")
    if not os.path.exists(prod_path) or not os.path.exists(txn_path):
        return None, None, "Add your CSVs to the data/ folder to view the dashboard."
    try:
        products = pd.read_csv(prod_path)
        transactions = pd.read_csv(txn_path, parse_dates=["date"])
        ensure_expected_columns(products, EXPECTED_PRODUCTS, "products.csv")
        ensure_expected_columns(transactions, EXPECTED_TXN, "transactions.csv")
        transactions["type"] = transactions["type"].str.lower().str.strip()
        transactions["qty_out"] = np.where(transactions["type"]=="out", transactions["quantity"], 0)
        transactions["qty_in"]  = np.where(transactions["type"]=="in",  transactions["quantity"], 0)
        return products, transactions, ""
    except Exception as e:
        return None, None, f"Error reading data files: {e}"

def eoq(D: float, S: float, H: float) -> float:
    if H <= 0 or D <= 0:
        return 0.0
    import math
    return math.sqrt(2 * D * S / H)

def reorder_point(avg_daily_demand: float, lead_time_days: float, z: float, sigma_daily: float) -> float:
    import math
    ddlt = avg_daily_demand * lead_time_days
    safety = z * sigma_daily * math.sqrt(max(lead_time_days, 0))
    return ddlt + safety
