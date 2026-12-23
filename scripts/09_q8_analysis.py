import pandas as pd

# Load orders since launch
orders = pd.read_csv("data/processed/orders_since_launch.csv")

# Filter delivered night orders only
night_orders = orders[
    (orders["order_period"] == "Night") &
    (orders["status"] == "DELIVERED")
].copy()

# Count night orders per customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_order_count")
)

# Calculate repeat customers
total_night_customers = len(customer_orders)

repeat_customers = (
    customer_orders["night_order_count"] >= 2
).sum()

# Calculate repeat rate
repeat_rate = (
    repeat_customers / total_night_customers
) * 100

print("--- Q8: Night Repeat Rate ---")
print("Total night customers:", total_night_customers)
print("Repeat customers:", repeat_customers)
print(f"Night repeat rate: {repeat_rate:.2f}%")

# Save results
q8_result = pd.DataFrame({
    "total_night_customers": [total_night_customers],
    "repeat_customers": [repeat_customers],
    "night_repeat_rate": [round(repeat_rate, 2)]
})

q8_result.to_csv(
    "data/processed/q8_night_repeat_rate.csv",
    index=False
)

print("Q8 results saved successfully!")