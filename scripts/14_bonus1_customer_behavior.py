import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD CLEANED ORDERS
# ==========================================

orders = pd.read_csv(
    "data/processed/orders_since_launch.csv"
)

# Keep only delivered orders
orders = orders[
    orders["status"] == "DELIVERED"
].copy()

# ==========================================
# STEP 2: IDENTIFY NIGHT CUSTOMERS
# ==========================================

night_customers = set(
    orders.loc[
        orders["order_period"] == "Night",
        "customer_id"
    ]
)

# ==========================================
# STEP 3: CLASSIFY CUSTOMERS
# ==========================================

orders["customer_group"] = orders["customer_id"].apply(
    lambda x: "Night Users"
    if x in night_customers
    else "Day-Only Users"
)

# ==========================================
# STEP 4: COUNT DAY ORDERS PER CUSTOMER
# ==========================================

customer_summary = (
    orders.groupby(["customer_id", "customer_group"])
    .agg(
        day_orders=(
            "order_period",
            lambda x: (x == "Day").sum()
        )
    )
    .reset_index()
)

# ==========================================
# STEP 5: COMPARE CUSTOMER GROUPS
# ==========================================

bonus1 = (
    customer_summary.groupby("customer_group")
    .agg(
        total_customers=("customer_id", "count"),
        total_day_orders=("day_orders", "sum"),
        avg_day_orders=("day_orders", "mean")
    )
    .round(2)
)

print("\n--- Bonus 1: Customer Behavior ---")
print(bonus1)

# ==========================================
# STEP 6: CALCULATE DIFFERENCE
# ==========================================

night_avg = bonus1.loc["Night Users", "avg_day_orders"]
day_avg = bonus1.loc["Day-Only Users", "avg_day_orders"]

if day_avg > 0:
    lift = ((night_avg - day_avg) / day_avg) * 100

    print(
        "\nDaytime ordering difference:",
        round(lift, 2),
        "%"
    )

# ==========================================
# STEP 7: SAVE RESULTS
# ==========================================

Path("results").mkdir(parents=True, exist_ok=True)

bonus1.to_csv("results/bonus1_customer_behavior.csv")

print("\nBonus 1 results saved successfully!")