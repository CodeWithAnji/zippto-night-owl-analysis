import pandas as pd
from pathlib import Path

# Load delivered orders
orders = pd.read_csv(
    "data/processed/delivered_orders.csv"
)

# Calculate on-time delivery
orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
)

# Calculate percentage by order period
q5_summary = orders.groupby("order_period").agg(
    total_orders=("order_id", "count"),
    on_time_percentage=("on_time", "mean")
).reset_index()

# Convert to percentage
q5_summary["on_time_percentage"] = (
    q5_summary["on_time_percentage"] * 100
).round(2)

# Display results
print("--- Q5: On-Time Delivery Percentage ---")
print(q5_summary)

# Save results
output_dir = Path("data/processed")

q5_summary.to_csv(
    output_dir / "q5_on_time_delivery.csv",
    index=False
)

print("Q5 results saved successfully!")