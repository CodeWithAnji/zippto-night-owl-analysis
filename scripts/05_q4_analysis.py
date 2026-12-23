import pandas as pd
from pathlib import Path

# Load delivered orders
orders = pd.read_csv(
    "data/processed/delivered_orders.csv"
)

# Calculate Average Order Value
q4_summary = orders.groupby("order_period").agg(
    total_orders=("order_id", "count"),
    average_order_value=("gmv", "mean")
).reset_index()

# Round AOV
q4_summary["average_order_value"] = (
    q4_summary["average_order_value"].round(2)
)

# Display results
print("--- Q4: Average Order Value ---")
print(q4_summary)

# Save results
output_dir = Path("data/processed")

q4_summary.to_csv(
    output_dir / "q4_average_order_value.csv",
    index=False
)

print("Q4 results saved successfully!")