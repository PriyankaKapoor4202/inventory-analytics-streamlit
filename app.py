import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data import load_data, eoq, reorder_point, ensure_expected_columns

st.set_page_config(page_title="Inventory Analytics", page_icon="📦", layout="wide")

st.markdown("<h1 style='text-align:center'>📦 Inventory Analytics Dashboard</h1>", unsafe_allow_html=True)
st.caption("FIFO • FSN • EOQ")

df_products, df_txn, msg = load_data()

if msg:
    st.info(msg)
    st.markdown("**Expected files**: `data/products.csv`, `data/transactions.csv`")
    st.stop()

# Sidebar filters
with st.sidebar:
    st.markdown("### Filters")
    skus = ["All"] + sorted(df_products["sku"].unique().tolist())
    sku_sel = st.multiselect("SKU", skus, default=["All"])
    date_min, date_max = df_txn["date"].min().date(), df_txn["date"].max().date()
    date_range = st.date_input("Date range", value=(date_min, date_max), min_value=date_min, max_value=date_max)

# Filtered view
start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
work = df_txn[(df_txn["date"] >= start) & (df_txn["date"] <= end)].copy()
if "All" not in sku_sel:
    work = work[work["sku"].isin([s for s in sku_sel if s != "All"])]
    prods = df_products[df_products["sku"].isin(work["sku"].unique())].copy()
else:
    prods = df_products.copy()

# Derive balances & KPIs
agg = work.groupby(["sku"]).agg(qty_in=("qty_in","sum"), qty_out=("qty_out","sum")).reset_index()
agg["on_hand"] = agg["qty_in"] - agg["qty_out"]
merged = prods.merge(agg, on="sku", how="left").fillna({"qty_in":0,"qty_out":0,"on_hand":0})
merged["stock_value"] = merged["on_hand"] * merged["unit_cost"]

stock_value = merged["stock_value"].sum()

cons = work.groupby("sku")["qty_out"].sum().reset_index()
cons = cons.merge(prods[["sku","unit_cost"]], on="sku", how="left")
cons["consumption_value"] = cons["qty_out"] * cons["unit_cost"]
annual_factor = 365 / max((work["date"].max() - work["date"].min()).days, 1)
annual_cons_value = cons["consumption_value"].sum() * annual_factor
turns = (annual_cons_value / stock_value) if stock_value > 0 else 0.0

# naive proxy (can be replaced by service target hit rate if you track it)
stockout_rate = 0.0
service_level = 1 - stockout_rate

c1, c2, c3, c4 = st.columns(4)
c1.metric("Stock Value", f"$ {stock_value:,.0f}")
c2.metric("Inventory Turns", f"{turns:.2f}")
c3.metric("Stockout Rate", f"{stockout_rate:.1%}")
c4.metric("Service Level", f"{service_level:.1%}")

st.divider()

# Trend chart: daily net in/out
daily = work.groupby(["date","type"], as_index=False)["quantity"].sum()
fig = px.bar(daily, x="date", y="quantity", color="type", title="Daily Movements")
st.plotly_chart(fig, use_container_width=True)

# Consumption by SKU
st.subheader("Consumption by SKU (costed outflows)")
cons_sorted = cons.sort_values("consumption_value", ascending=False)
fig2 = px.bar(cons_sorted, x="sku", y="consumption_value", title="Annualized Consumption Value (proxy)")
st.plotly_chart(fig2, use_container_width=True)

# EOQ & Reorder tool
st.subheader("EOQ & Reorder Point")
sku_list = ["Select a SKU"] + sorted(prods["sku"].unique().tolist())
sel = st.selectbox("SKU", sku_list)

if sel != "Select a SKU":
    row = prods[prods["sku"] == sel].iloc[0]
    col1, col2, col3, col4, col5 = st.columns(5)
    d = col1.number_input("Avg daily demand (D/day)", value=float(row["demand_per_day"]), min_value=0.0)
    S = col2.number_input("Ordering cost (S)", value=float(row["ordering_cost"]), min_value=0.0)
    H = col3.number_input("Holding cost per unit per year (H)", value=float(row["holding_rate"])*float(row["unit_cost"]), min_value=0.0)
    L = col4.number_input("Lead time (days)", value=float(row["lead_time_days"]), min_value=0.0)
    z = col5.slider("Service factor z", 0.0, 3.0, 1.65, 0.05)
    sigma = st.number_input("Demand std dev (per day)", value=float(row.get("demand_std", 0.4)), min_value=0.0)

    eoq_units = eoq(D=d*365, S=S, H=H)
    rop_units = reorder_point(avg_daily_demand=d, lead_time_days=L, z=z, sigma_daily=sigma)

    k1, k2 = st.columns(2)
    k1.metric("EOQ (units)", f"{eoq_units:,.0f}")
    k2.metric("Reorder Point (units)", f"{rop_units:,.0f}")

st.caption("Note: Replace the proxy calculations with your org's exact KPI definitions if available.")
