
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD DATASETS
# ==========================================

orders = pd.read_csv("data/processed/orders_since_launch.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

# Convert timestamps to IST
orders["created_at_ist"] = (
    pd.to_datetime(orders["created_at_ist"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

# Keep delivered orders only
orders = orders[
    orders["status"].str.upper() == "DELIVERED"
].copy()

print("Delivered orders since launch:", len(orders))

# ==========================================
# STEP 2: CALCULATE NET REVENUE
# ==========================================

orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["order_hour"] = orders["created_at_ist"].dt.hour

# ==========================================
# STEP 3: CALCULATE RIDER COST
# ==========================================

rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

orders["rider_cost"] = orders["order_hour"].map(rider_cost_map)

if orders["rider_cost"].isna().any():
    raise ValueError("Some orders have missing rider costs.")

# ==========================================
# STEP 4: ORDER-LEVEL CONTRIBUTION
# ==========================================

orders["packaging_cost"] = 7.0

orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# ==========================================
# STEP 5: NIGHT STORE OPERATING COST
# ==========================================

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower() == "true"
].copy()

start_date = orders["created_at_ist"].min().date()
end_date = orders["created_at_ist"].max().date()

total_nights = (end_date - start_date).days + 1

cost_per_store_per_night = 2300.0

# Count night-enabled stores by city
stores_by_city = (
    night_stores.groupby("city")["store_id"].count()
)

# Include every night-enabled store-night,
# including store-nights with zero orders.
night_store_cost_by_city = (
    stores_by_city * total_nights * cost_per_store_per_night
)

total_night_store_cost = night_store_cost_by_city.sum()

print("\n--- Night Store Cost ---")
print("Analysis nights:", total_nights)
print("Night-enabled stores:", len(night_stores))
print("Total night store cost: ₹", total_night_store_cost)

# ==========================================
# STEP 6: DAY VS NIGHT CONTRIBUTION MARGIN
# ==========================================

margin_summary = orders.groupby("order_period").agg(
    total_orders=("order_id", "count"),
    total_margin=("contribution_margin", "sum")
)

# Deduct fixed night store operating costs
margin_summary.loc["Night", "total_margin"] -= total_night_store_cost

margin_summary["avg_margin"] = (
    margin_summary["total_margin"]
    / margin_summary["total_orders"]
)

# ==========================================
# STEP 7: DISPLAY RESULTS
# ==========================================

print("\n--- Q6: Day vs Night Profitability ---")
print(margin_summary.round(2).to_string())

# ==========================================
# STEP 8: SAVE RESULTS
# ==========================================

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

margin_summary.to_csv(
    output_dir / "q6_contribution_margin.csv"
)

print("\nQ6 results saved successfully!")
