import pandas as pd

# 1. Load original orders dataset
orders = pd.read_csv("data/raw/orders.csv")

# 2. Count timestamps ending with UTC indicator Z
utc_rows = orders["created_at"].astype(str).str.endswith("Z").sum()

# 3. Display results
print("\n--- Q11: UTC Timestamp Analysis ---")
print("Total raw rows:", len(orders))
print("Rows with UTC timestamps:", utc_rows)

# 4. Save results
q11_result = pd.DataFrame({
    "total_raw_rows": [len(orders)],
    "utc_timestamp_rows": [utc_rows]
})

q11_result.to_csv(
    "data/processed/q11_utc_timestamps.csv",
    index=False
)

print("\nQ11 results saved successfully!")