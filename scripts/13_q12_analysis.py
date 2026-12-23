import pandas as pd

# 1. Load datasets
# 1. Load datasets
orders = pd.read_csv("data/processed/orders_since_launch.csv")
experiment = pd.read_csv("data/raw/experiment_assignment.csv")
print("Total loaded orders:", len(orders))
print("Earliest order:", orders["created_at_ist"].min())
print("Latest order:", orders["created_at_ist"].max())

# 2. Filter night orders
night_orders = orders[
    (orders["order_period"] == "Night") &
    (orders["status"] == "DELIVERED")
].copy()

# 3. Count night orders per customer
customer_night_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# 4. Merge experiment assignments with night orders
experiment_results = experiment.merge(
    customer_night_orders,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

# 5. Calculate group-wise results
summary = experiment_results.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    total_night_orders=("night_orders", "sum")
).reset_index()

# 6. Calculate night orders per assigned user
summary["night_orders_per_user"] = (
    summary["total_night_orders"] /
    summary["assigned_users"]
)

# 7. Calculate percentage lift
free_delivery_rate = summary.loc[
    summary["experiment_group"] == "free_delivery",
    "night_orders_per_user"
].iloc[0]

control_rate = summary.loc[
    summary["experiment_group"] == "control",
    "night_orders_per_user"
].iloc[0]

percentage_lift = (
    (free_delivery_rate - control_rate) /
    control_rate
) * 100

# 8. Display results
print("\n--- Q12: Free Delivery Experiment ---")
print(summary.to_string(index=False))

print(f"\nFree delivery night orders per user: {free_delivery_rate:.4f}")
print(f"Control night orders per user: {control_rate:.4f}")
print(f"Percentage lift: {percentage_lift:.2f}%")

# 9. Save results
summary.to_csv(
    "data/processed/q12_experiment_results.csv",
    index=False
)

print("\nQ12 results saved successfully!")