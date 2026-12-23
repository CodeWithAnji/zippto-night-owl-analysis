import pandas as pd

# 1. Load dataset
orders = pd.read_csv("data/processed/orders_since_launch.csv")

# 2. Filter night orders
night_orders = orders[
    orders["order_period"] == "Night"
].copy()

# 3. Count night orders per customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_order_count")
)

# 4. Calculate total customers and repeat customers
total_night_customers = len(customer_orders)

repeat_customers = (
    customer_orders["night_order_count"] >= 2
).sum()

# 5. Calculate night repeat rate
repeat_rate = (
    repeat_customers / total_night_customers
) * 100

# 6. Display results
print("\n--- Q8: Night Repeat Rate ---")
print("Total customers with at least one night order:", total_night_customers)
print("Customers with 2 or more night orders:", repeat_customers)
print(f"Night repeat rate: {repeat_rate:.2f}%")

# 7. Save results
q8_result = pd.DataFrame({
    "total_night_customers": [total_night_customers],
    "repeat_customers": [repeat_customers],
    "night_repeat_rate": [round(repeat_rate, 2)]
})

q8_result.to_csv(
    "data/processed/q8_night_repeat_rate.csv",
    index=False
)

print("\nQ8 results saved successfully!")