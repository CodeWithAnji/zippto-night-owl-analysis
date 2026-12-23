import pandas as pd
import json

# Load CSV datasets
orders = pd.read_csv("data/raw/orders.csv")
customers = pd.read_csv("data/raw/customers.csv")
stores = pd.read_csv("data/raw/stores.csv")
riders = pd.read_csv("data/raw/riders.csv")
experiment = pd.read_csv("data/raw/experiment_assignment.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

# Load JSON dataset
with open("data/raw/cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("All 7 datasets loaded successfully")

# Check rows and columns
datasets = {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment": experiment,
    "Rider Cost": rider_cost
}

for name, df in datasets.items():
    print("\n", name)
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])
    print("Column names:", df.columns.tolist())


# Check missing values
for name, df in datasets.items():
    print("\n", name)
    print("Missing values:")
    print(df.isnull().sum())

# Duplicate check
print("\n--- Duplicate Check ---")

print("Total rows:", len(orders))

print("Duplicate rows:", orders.duplicated().sum())

print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

# Remove exact duplicate rows
orders_clean = orders.drop_duplicates().copy()

print("\n--- After Removing Exact Duplicates ---")
print("Original rows:", len(orders))
print("Cleaned rows:", len(orders_clean))
print("Rows removed:", len(orders) - len(orders_clean))

print("Remaining duplicate order IDs:",
      orders_clean["order_id"].duplicated().sum())

# Find records with repeated order IDs
duplicates = orders_clean[
    orders_clean["order_id"].duplicated(keep=False)
]

# Show all records for the first repeated order ID
first_id = duplicates["order_id"].iloc[0]

print("\n--- Repeated Order Example ---")
print(
    duplicates[duplicates["order_id"] == first_id]
    .to_string(index=False)
)

# Check source systems for repeated orders
print("\n--- Duplicate Source Analysis ---")

print(duplicates["source_system"].value_counts())

print("\n--- Duplicate Order Status ---")

print(duplicates["status"].value_counts())

# Check whether repeated IDs have different order details
columns_to_check = [
    "customer_id", "store_id", "rider_id", "status",
    "gmv", "discount", "delivery_fee"
]

for column in columns_to_check:
    conflicts = duplicates.groupby("order_id")[column].nunique()
    print(column, "conflicting IDs:", (conflicts > 1).sum())


# Prefer app records when an order ID appears more than once
orders_clean = (
    orders_clean
    .assign(priority=orders_clean["source_system"].map(
        {"app": 0, "legacy_pos": 1}
    ).fillna(2))
    .sort_values("priority", kind="stable")
    .drop_duplicates(subset="order_id", keep="first")
    .drop(columns="priority")
    .copy()
)

print("\n--- After Removing Repeated IDs ---")
print("Rows remaining:", len(orders_clean))
print("Duplicate order IDs:", orders_clean["order_id"].duplicated().sum())

# Check test orders
print("\n--- Test Order Check ---")

print(orders_clean["is_test"].value_counts())

print("\nTest orders:",
      (orders_clean["is_test"] == True).sum())

print("Non-test orders:",
      (orders_clean["is_test"] == False).sum())

# Remove test orders
orders_clean = orders_clean[
    orders_clean["is_test"] == False
].copy()

print("\n--- After Removing Test Orders ---")
print("Remaining orders:", len(orders_clean))

# Check order statuses
print("\n--- Order Status Check ---")

print(orders_clean["status"].value_counts())

# Inspect refunded orders
refunds = orders_clean[orders_clean["status"] == "REFUNDED"]

print("\n--- Refund Check ---")
print(
    refunds[["order_id", "status", "gmv", "discount", "delivery_fee"]]
    .head(5)
    .to_string(index=False)
)
# Match refunds to original orders
refunds = orders_clean[
    orders_clean["status"] == "REFUNDED"
].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

matched = refunds["original_order_id"].isin(
    orders_clean["order_id"]
)

print("\n--- Refund Matching Check ---")
print("Total refunds:", len(refunds))
print("Matched refunds:", matched.sum())
print("Unmatched refunds:", (~matched).sum())
# Separate cancelled orders
cancelled_orders = orders_clean[
    orders_clean["status"] == "CANCELLED"
].copy()

# Keep delivered and refunded records for analysis
analysis_orders = orders_clean[
    orders_clean["status"].isin(["DELIVERED", "REFUNDED"])
].copy()

print("\n--- After Separating Cancellations ---")
print("Cancelled orders:", len(cancelled_orders))
print("Records for analysis:", len(analysis_orders))

# Check timestamp formats
print("\n--- Timestamp Check ---")

print(analysis_orders.groupby("source_system")["created_at"].first())

# Standardize timestamps to IST
analysis_orders["created_at_ist"] = (
    pd.to_datetime(
        analysis_orders["created_at"],
        format="mixed",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
)

# Correct app timestamps, which are already local
app_mask = analysis_orders["source_system"] == "app"

analysis_orders.loc[app_mask, "created_at_ist"] = (
    analysis_orders.loc[app_mask, "created_at_ist"]
    - pd.Timedelta(hours=5, minutes=30)
)

print("\n--- Converted Timestamps ---")

print(
    analysis_orders[
        ["source_system", "created_at", "created_at_ist"]
    ].groupby("source_system").head(3).to_string(index=False)
)

# Step 26: Classify Night and Day orders

analysis_orders["order_period"] = analysis_orders[
    "created_at_ist"
].dt.hour.apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

# Filter orders since night delivery launch
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

since_launch = analysis_orders[
    analysis_orders["created_at_ist"] >= launch_date
].copy()

# Display Night and Day order counts
print("\n--- Night and Day Orders Since Launch ---")

print(since_launch["order_period"].value_counts())

# Question 1: Total delivered orders after cleaning

delivered_orders = orders_clean[
    orders_clean["status"].str.upper() == "DELIVERED"
]

total_delivered = len(delivered_orders)

print("\n--- Question 1 ---")
print("Total Delivered Orders:", total_delivered)

# Question 2: Net GMV by City
# Standardize city names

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

since_launch["city"] = (
    since_launch["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)
city_gmv = since_launch.groupby("city")["gmv"].sum()

city_gmv = city_gmv.sort_values(ascending=False)

print("\n--- Question 2: Net GMV by City ---")
print(city_gmv)

# Question 3: Night Order Percentage

# Consider delivered orders only
delivered_since_launch = since_launch[
    since_launch["status"].str.upper() == "DELIVERED"
].copy()

total_orders = len(delivered_since_launch)

night_orders = len(
    delivered_since_launch[
        delivered_since_launch["order_period"] == "Night"
    ]
)

night_percentage = (night_orders / total_orders) * 100

print("\n--- Question 3: Night Order Share ---")
print("Total Delivered Orders:", total_orders)
print("Night Orders:", night_orders)
print("Night Order Percentage:", round(night_percentage, 2), "%")

# Question 4: Average Order Value

aov = delivered_since_launch.groupby(
    "order_period"
)["gmv"].mean()

print("\n--- Question 4: Average Order Value ---")
print(aov.round(2))
# Question 5: On-time Delivery Percentage

delivered_since_launch["on_time"] = (
    delivered_since_launch["delivered_minutes"]
    <= delivered_since_launch["promised_minutes"]
)

on_time_percentage = (
    delivered_since_launch.groupby("order_period")["on_time"]
    .mean() * 100
)

print("\n--- Question 5: On-time Delivery Percentage ---")
print(on_time_percentage.round(2))

# Question 6: Inspect cost-related data

print("\n--- Order Columns ---")
print(delivered_since_launch.columns.tolist())

print("\n--- Rider Cost Columns ---")
print(rider_cost.columns.tolist())

print("\n--- Rider Cost Sample ---")
print(rider_cost.head())

# Step 33.2: Calculate Net Revenue

delivered_since_launch["net_revenue"] = (
    0.22 * (
        delivered_since_launch["gmv"]
        - delivered_since_launch["discount"]
    )
    + delivered_since_launch["delivery_fee"]
)

# Extract order hour in IST
delivered_since_launch["order_hour"] = (
    delivered_since_launch["created_at_ist"].dt.hour
)

# Map rider cost based on order hour
rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

delivered_since_launch["rider_cost"] = (
    delivered_since_launch["order_hour"]
    .map(rider_cost_map)
)

# Display sample results
print("\n--- Net Revenue and Rider Cost ---")

print(delivered_since_launch[
    ["gmv", "discount", "delivery_fee",
     "net_revenue", "order_hour", "rider_cost"]
].head(10))

# Check for missing rider costs
print("\nMissing Rider Costs:",
      delivered_since_launch["rider_cost"].isna().sum())

# Step 6.2: Contribution Margin Before Store Costs

delivered_since_launch["packaging_cost"] = 7

delivered_since_launch["contribution_margin"] = (
    delivered_since_launch["net_revenue"]
    - delivered_since_launch["rider_cost"]
    - delivered_since_launch["packaging_cost"]
)

print("\n--- Contribution Margin Sample ---")

print(
    delivered_since_launch[
        ["order_period", "net_revenue",
         "rider_cost", "packaging_cost",
         "contribution_margin"]
    ].head(10)
)

# Step 6.3: Inspect Store Data

print("\n--- Store Columns ---")
print(stores.columns.tolist())

print("\n--- Store Sample ---")
print(stores.head(10))

print("\n--- Total Stores ---")
print(len(stores))

# Step 6.3: Night Store Operating Costs

night_stores = stores[stores["night_enabled"] == True]

print("\n--- Night Enabled Stores ---")
print(len(night_stores))

print("\n--- Night Stores by City ---")
print(night_stores.groupby("city").size())

# Calculate analysis period
start_date = since_launch["created_at_ist"].min().date()
end_date = since_launch["created_at_ist"].max().date()

total_nights = (end_date - start_date).days + 1

print("\n--- Analysis Period ---")
print("Start Date:", start_date)
print("End Date:", end_date)
print("Total Nights:", total_nights)

# Calculate total night operating cost
night_store_cost = len(night_stores) * total_nights * 2300

print("\n--- Total Night Store Cost ---")
print("₹", night_store_cost)

# Step 6.4: Day vs Night Contribution Margin

margin_summary = delivered_since_launch.groupby(
    "order_period"
).agg(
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

print("\n--- Day vs Night Margin ---")
print(margin_summary.round(2))
# Step 6.6: Save Margin Summary

from pathlib import Path

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

margin_summary.to_csv(
    output_dir / "day_night_margin_summary.csv"
)

print("\n--- File Saved Successfully ---")
print(output_dir / "day_night_margin_summary.csv")

# ==========================================
# SAVE BUSINESS QUESTION RESULTS: Q1 TO Q5
# ==========================================

from pathlib import Path
import pandas as pd

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)


# Q1: Total Delivered Orders

q1_summary = pd.DataFrame({
    "metric": ["Total Delivered Orders"],
    "value": [
        (orders_clean["status"] == "DELIVERED").sum()
    ]
})

q1_summary.to_csv(
    output_dir / "q1_total_orders.csv",
    index=False
)


# Q2: Net GMV by City

q2_summary = since_launch.groupby("city").agg(
    net_gmv=("gmv", "sum")
).reset_index()

q2_summary.to_csv(
    output_dir / "q2_city_gmv.csv",
    index=False
)


# Q3: Night Order Percentage

total_orders = len(delivered_since_launch)

night_orders = (
    delivered_since_launch["order_period"] == "Night"
).sum()

q3_summary = pd.DataFrame({
    "total_orders": [total_orders],
    "night_orders": [night_orders],
    "night_percentage": [
        round(night_orders / total_orders * 100, 2)
    ]
})

q3_summary.to_csv(
    output_dir / "q3_night_orders.csv",
    index=False
)


# Q4: Average Order Value - Day vs Night

q4_summary = delivered_since_launch.groupby(
    "order_period"
).agg(
    total_orders=("order_id", "count"),
    average_order_value=("gmv", "mean")
).reset_index()

q4_summary["average_order_value"] = (
    q4_summary["average_order_value"].round(2)
)

q4_summary.to_csv(
    output_dir / "q4_average_order_value.csv",
    index=False
)


# Q5: On-Time Delivery Percentage

q5_summary = delivered_since_launch.groupby(
    "order_period"
).agg(
    total_orders=("order_id", "count"),
    on_time_percentage=("on_time", "mean")
).reset_index()

q5_summary["on_time_percentage"] = (
    q5_summary["on_time_percentage"] * 100
).round(2)

q5_summary.to_csv(
    output_dir / "q5_on_time_delivery.csv",
    index=False
)


# ==========================================
# DISPLAY ALL RESULTS
# ==========================================

print("\n--- Q1: Total Orders ---")
print(q1_summary)

print("\n--- Q2: City GMV ---")
print(q2_summary)

print("\n--- Q3: Night Orders ---")
print(q3_summary)

print("\n--- Q4: Average Order Value ---")
print(q4_summary)

print("\n--- Q5: On-Time Delivery ---")
print(q5_summary)

print("\nAll Q1 to Q5 results saved successfully!")