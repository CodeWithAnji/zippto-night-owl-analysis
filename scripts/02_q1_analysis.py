import pandas as pd
from pathlib import Path

# Load cleaned orders
orders = pd.read_csv("data/processed/orders_clean.csv")

# Q1: Total Delivered Orders
total_delivered = (orders["status"] == "DELIVERED").sum()

print("--- Question 1 ---")
print("Total Delivered Orders:", total_delivered)

# Save results
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

q1_summary = pd.DataFrame({
    "metric": ["Total Delivered Orders"],
    "value": [total_delivered]
})

q1_summary.to_csv(
    output_dir / "q1_total_orders.csv",
    index=False
)

print("Q1 results saved successfully!")