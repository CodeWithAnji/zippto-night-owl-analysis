import pandas as pd
from pathlib import Path

# Load delivered orders
orders = pd.read_csv(
    "data/processed/delivered_orders.csv"
)

# Calculate total delivered orders
total_orders = len(orders)

# Calculate night orders
night_orders = (
    orders["order_period"] == "Night"
).sum()

# Calculate night order percentage
night_percentage = (
    night_orders / total_orders
) * 100

# Display results
print("--- Q3: Night Order Percentage ---")
print("Total Delivered Orders:", total_orders)
print("Night Orders:", night_orders)
print("Night Order Percentage:", round(night_percentage, 2), "%")

# Save results
output_dir = Path("data/processed")

q3_summary = pd.DataFrame({
    "total_orders": [total_orders],
    "night_orders": [night_orders],
    "night_percentage": [round(night_percentage, 2)]
})

q3_summary.to_csv(
    output_dir / "q3_night_orders.csv",
    index=False
)

print("Q3 results saved successfully!")