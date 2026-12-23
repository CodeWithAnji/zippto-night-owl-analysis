import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD DATASETS
# ==========================================

delivered = pd.read_csv(
    "data/processed/delivered_orders.csv"
)

since_launch = pd.read_csv(
    "data/processed/orders_since_launch.csv"
)

# ==========================================
# STEP 2: SEPARATE ORDERS AND REFUNDS
# ==========================================

orders = since_launch[
    since_launch["status"] == "DELIVERED"
].copy()

refunds = since_launch[
    since_launch["status"] == "REFUNDED"
].copy()

# ==========================================
# STEP 3: MATCH REFUNDS TO ORIGINAL ORDERS
# ==========================================

refunds["original_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

period_map = delivered.set_index("order_id")["order_period"]

refunds["original_period"] = refunds["original_id"].map(
    period_map
)

# Exclude confirmed pre-launch refunds
excluded_refunds = refunds["original_period"].isna().sum()

refunds = refunds.dropna(
    subset=["original_period"]
)

# ==========================================
# STEP 4: CALCULATE TOTAL GMV
# ==========================================

total_gmv = orders.groupby("order_period")["gmv"].sum()

# ==========================================
# STEP 5: CALCULATE REFUND GMV
# ==========================================

refund_gmv = (
    refunds.groupby("original_period")["gmv"]
    .sum()
    .abs()
)

# ==========================================
# STEP 6: CALCULATE REFUND RATE
# ==========================================

q9 = pd.DataFrame({
    "total_gmv": total_gmv,
    "refund_gmv": refund_gmv
})

q9["refund_rate_pct"] = (
    q9["refund_gmv"] / q9["total_gmv"] * 100
).round(2)

# ==========================================
# STEP 7: DISPLAY RESULTS
# ==========================================

print("\n--- Q9: Refund GMV Rate ---")
print(q9)

print("\nMatched refunds:", len(refunds))
print("Excluded pre-launch refunds:", excluded_refunds)

# ==========================================
# STEP 8: SAVE RESULTS
# ==========================================

Path("results").mkdir(parents=True, exist_ok=True)

q9.to_csv("results/q9_refund_rate.csv")

print("\nQ9 results saved successfully!")