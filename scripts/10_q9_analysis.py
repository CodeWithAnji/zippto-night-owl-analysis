import pandas as pd

# 1. Load orders since launch
orders = pd.read_csv("data/processed/orders_since_launch.csv")

# 2. Separate delivered and refunded records
delivered = orders[orders["status"] == "DELIVERED"].copy()
refunded = orders[orders["status"] == "REFUNDED"].copy()

# 3. Calculate GMV by order period
gmv = delivered.groupby("order_period")["gmv"].sum()

# 4. Calculate refunded GMV by order period
refund_gmv = (
    refunded.groupby("order_period")["gmv"]
    .sum()
    .abs()
)

# 5. Combine results
summary = pd.DataFrame({
    "total_gmv": gmv,
    "refunded_gmv": refund_gmv
}).fillna(0)

# 6. Calculate refund rate
summary["refund_rate"] = (
    summary["refunded_gmv"] / summary["total_gmv"]
) * 100

# 7. Display results
print("\n--- Q9: Refund GMV Rate ---")
print(summary.to_string())

# 8. Save results
summary.to_csv(
    "data/processed/q9_refund_rate.csv"
)

print("\nQ9 results saved successfully!")