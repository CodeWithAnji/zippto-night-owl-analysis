
import pandas as pd

# Load raw orders
orders = pd.read_csv("data/raw/orders.csv")

# Remove exact duplicate rows
orders_exact = orders.drop_duplicates().copy()

exact_duplicates_removed = len(orders) - len(orders_exact)

# Remove additional duplicate order IDs
orders_final = (
    orders_exact
    .assign(priority=orders_exact["source_system"].map(
        {"app": 0, "legacy_pos": 1}
    ).fillna(2))
    .sort_values("priority", kind="stable")
    .drop_duplicates(subset="order_id", keep="first")
    .drop(columns="priority")
)

additional_duplicates_removed = len(orders_exact) - len(orders_final)

total_duplicates_removed = len(orders) - len(orders_final)

print("\n--- Q10: Duplicate Order Rows Removed ---")
print("Raw rows:", len(orders))
print("Exact duplicates removed:", exact_duplicates_removed)
print("Additional duplicate IDs removed:", additional_duplicates_removed)
print("Total rows removed:", total_duplicates_removed)
print("Final rows:", len(orders_final))

# Save results
result = pd.DataFrame({
    "raw_rows": [len(orders)],
    "exact_duplicates_removed": [exact_duplicates_removed],
    "additional_duplicates_removed": [additional_duplicates_removed],
    "total_rows_removed": [total_duplicates_removed],
    "final_rows": [len(orders_final)]
})

result.to_csv("data/processed/q10_duplicate_orders.csv", index=False)

print("\nQ10 results saved successfully!")
