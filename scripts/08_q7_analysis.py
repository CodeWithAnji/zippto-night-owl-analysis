import pandas as pd

# 1. Load datasets
orders = pd.read_csv("data/processed/delivered_orders.csv")
since_launch = pd.read_csv("data/processed/orders_since_launch.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

# 2. Convert timestamps to IST
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

since_launch["created_at_ist"] = pd.to_datetime(
    since_launch["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# 3. Calculate the number of nights in the analysis period
start_date = since_launch["created_at_ist"].min().date()
end_date = since_launch["created_at_ist"].max().date()

total_nights = (end_date - start_date).days + 1

print("Analysis nights:", total_nights)

# 4. Select night orders
night_orders = orders[
    orders["order_period"] == "Night"
].copy()

# 5. Normalize city names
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
    night_orders["city"].astype(str).str.strip().str.lower()
    .map(city_mapping)
    .fillna(night_orders["city"])
)

stores["city"] = (
    stores["city"].astype(str).str.strip().str.lower()
    .map(city_mapping)
    .fillna(stores["city"])
)

# 6. Calculate rider cost using order hour
night_orders["hour"] = night_orders["created_at_ist"].dt.hour

night_orders = night_orders.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

print("Missing rider costs:", night_orders["rider_cost_per_order"].isna().sum())

# 7. Calculate contribution margin per order
night_orders["net_revenue"] = (
    0.22 * (night_orders["gmv"] - night_orders["discount"])
    + night_orders["delivery_fee"]
)

night_orders["contribution_margin"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - 7
)

# 8. Calculate variable contribution margin city-wise
city_margin = night_orders.groupby("city").agg(
    night_orders=("order_id", "count"),
    variable_margin=("contribution_margin", "sum")
).reset_index()

# 9. Calculate night-enabled stores in each city
night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
]

store_counts = (
    night_stores.groupby("city")
    .size()
    .reset_index(name="night_enabled_stores")
)

# 10. Calculate fixed operating cost
city_margin = city_margin.merge(
    store_counts,
    on="city",
    how="left"
)

city_margin["night_enabled_stores"] = (
    city_margin["night_enabled_stores"].fillna(0)
)

city_margin["store_operating_cost"] = (
    city_margin["night_enabled_stores"] * total_nights * 2300
)

# 11. Calculate final margin per night order
city_margin["total_margin"] = (
    city_margin["variable_margin"]
    - city_margin["store_operating_cost"]
)

city_margin["margin_per_night_order"] = (
    city_margin["total_margin"] / city_margin["night_orders"]
)

# 12. Sort and save results
city_margin = city_margin.sort_values(
    "margin_per_night_order"
)

city_margin.to_csv(
    "data/processed/q7_city_night_margin.csv",
    index=False
)

print("\n--- Q7: City-wise Night Contribution Margin ---")
print(city_margin.to_string(index=False))

print("\nQ7 results saved successfully!")