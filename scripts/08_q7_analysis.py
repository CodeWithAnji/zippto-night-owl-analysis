
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD DATASETS
# ==========================================

orders = pd.read_csv("data/processed/orders_since_launch.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

# Convert timestamps to IST
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Keep delivered orders only
orders = orders[
    orders["status"].str.upper() == "DELIVERED"
].copy()

print("Delivered orders since launch:", len(orders))

# ==========================================
# STEP 2: CALCULATE ANALYSIS PERIOD
# ==========================================

start_date = orders["created_at_ist"].min().date()
end_date = orders["created_at_ist"].max().date()

total_nights = (end_date - start_date).days + 1

print("Analysis nights:", total_nights)

# ==========================================
# STEP 3: SELECT NIGHT ORDERS
# ==========================================

night_orders = orders[
    orders["order_period"] == "Night"
].copy()

# ==========================================
# STEP 4: NORMALIZE CITY NAMES
# ==========================================

city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram"
}

night_orders["city"] = (
    night_orders["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
    .fillna(night_orders["city"])
)

stores["city"] = (
    stores["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
    .fillna(stores["city"])
)

# ==========================================
# STEP 5: CALCULATE RIDER COST
# ==========================================

night_orders["hour"] = night_orders["created_at_ist"].dt.hour

rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

night_orders["rider_cost"] = (
    night_orders["hour"].map(rider_cost_map)
)

if night_orders["rider_cost"].isna().any():
    raise ValueError("Some night orders have missing rider costs.")

print("Missing rider costs:", night_orders["rider_cost"].isna().sum())

# ==========================================
# STEP 6: CALCULATE VARIABLE CONTRIBUTION
# ==========================================

night_orders["net_revenue"] = (
    0.22 * (night_orders["gmv"] - night_orders["discount"])
    + night_orders["delivery_fee"]
)

night_orders["packaging_cost"] = 7.0

night_orders["contribution_margin"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost"]
    - night_orders["packaging_cost"]
)

# ==========================================
# STEP 7: CITY-WISE VARIABLE MARGIN
# ==========================================

city_margin = night_orders.groupby("city").agg(
    night_orders=("order_id", "count"),
    variable_margin=("contribution_margin", "sum")
).reset_index()

# ==========================================
# STEP 8: NIGHT-ENABLED STORES BY CITY
# ==========================================

night_stores = stores[
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
]

store_counts = (
    night_stores.groupby("city")["store_id"]
    .count()
    .reset_index(name="night_enabled_stores")
)

# ==========================================
# STEP 9: CALCULATE FIXED NIGHT STORE COST
# ==========================================

city_margin = city_margin.merge(
    store_counts,
    on="city",
    how="left"
)

city_margin["night_enabled_stores"] = (
    city_margin["night_enabled_stores"].fillna(0)
)

city_margin["store_operating_cost"] = (
    city_margin["night_enabled_stores"]
    * total_nights
    * 2300.0
)

# ==========================================
# STEP 10: FINAL CONTRIBUTION MARGIN
# ==========================================

city_margin["total_margin"] = (
    city_margin["variable_margin"]
    - city_margin["store_operating_cost"]
)

city_margin["margin_per_night_order"] = (
    city_margin["total_margin"]
    / city_margin["night_orders"]
)

# Sort from most negative to least negative
city_margin = city_margin.sort_values(
    "margin_per_night_order"
)

# ==========================================
# STEP 11: DISPLAY AND SAVE RESULTS
# ==========================================

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

city_margin.to_csv(
    output_dir / "q7_city_night_margin.csv",
    index=False
)

print("\n--- Q7: City-wise Night Contribution Margin ---")
print(city_margin.round(2).to_string(index=False))

print("\nQ7 results saved successfully!")
