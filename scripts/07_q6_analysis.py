
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD DATASETS
# ==========================================

orders = pd.read_csv("data/processed/delivered_orders.csv")

since_launch = pd.read_csv(
    "data/processed/orders_since_launch.csv"
)

rider_cost = pd.read_csv(
    "data/raw/cost_rider_by_hour.csv"
)

stores = pd.read_csv("data/raw/stores.csv")

# Convert timestamp to IST
since_launch["created_at_ist"] = (
    pd.to_datetime(since_launch["created_at_ist"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

orders["created_at_ist"] = (
    pd.to_datetime(orders["created_at_ist"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

print("All Q6 datasets loaded successfully!")

# ==========================================
# STEP 2: CALCULATE NET REVENUE
# ==========================================

orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# Extract order hour
orders["order_hour"] = orders["created_at_ist"].dt.hour

# ==========================================
# STEP 3: CALCULATE RIDER COST
# ==========================================

rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

orders["rider_cost"] = (
    orders["order_hour"].map(rider_cost_map)
)

print("Missing rider costs:", orders["rider_cost"].isna().sum())

# ==========================================
# STEP 4: CALCULATE CONTRIBUTION MARGIN
# ==========================================

orders["packaging_cost"] = 7

orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# ==========================================
# STEP 5: CALCULATE NIGHT STORE COST
# ==========================================

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower() == "true"
]

start_date = since_launch["created_at_ist"].min().date()
end_date = since_launch["created_at_ist"].max().date()

total_nights = (end_date - start_date).days + 1

night_store_cost = (
    len(night_stores) * total_nights * 2300
)

print("\n--- Night Store Operating Cost ---")
print("Night Enabled Stores:", len(night_stores))
print("Analysis Nights:", total_nights)
print("Total Night Store Cost: ₹", night_store_cost)

# ==========================================
# STEP 6: DAY VS NIGHT PROFITABILITY
# ==========================================

margin_summary = orders.groupby("order_period").agg(
    total_orders=("order_id", "count"),
    total_margin=("contribution_margin", "sum"),
    avg_margin=("contribution_margin", "mean")
)

# Deduct night store operating costs
margin_summary.loc["Night", "total_margin"] -= night_store_cost

# Recalculate average margin per order
margin_summary["avg_margin"] = (
    margin_summary["total_margin"]
    / margin_summary["total_orders"]
)

# ==========================================
# STEP 7: DISPLAY RESULTS
# ==========================================

print("\n--- Q6: Day vs Night Profitability ---")
print(margin_summary.round(2))

# ==========================================
# STEP 8: SAVE RESULTS
# ==========================================

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

margin_summary.to_csv(
    output_dir / "day_night_margin_summary.csv"
)

print("\nQ6 results saved successfully!")
print("\n--- Complete Q6 Results ---")
print(margin_summary.round(2).to_string())