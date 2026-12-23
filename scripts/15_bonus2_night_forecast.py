import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD CLEANED DATA
# ==========================================

orders = pd.read_csv(
    "data/processed/orders_since_launch.csv"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# ==========================================
# STEP 2: FILTER NIGHT ORDERS
# ==========================================

night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["order_period"] == "Night")
].copy()

# ==========================================
# STEP 3: WEEKLY DEMAND
# ==========================================

weekly_demand = (
    night_orders
    .set_index("created_at_ist")
    .resample("W-SUN")
    .size()
    .reset_index(name="night_orders")
)

weekly_demand.rename(
    columns={"created_at_ist": "week_ending"},
    inplace=True
)

# ==========================================
# STEP 4: TRAIN AND TEST SPLIT
# ==========================================

train = weekly_demand.iloc[:-2].copy()
test = weekly_demand.iloc[-2:].copy()

# ==========================================
# STEP 5: MOVING AVERAGE MODEL
# ==========================================

# Use last 3 training weeks
prediction = train["night_orders"].tail(3).mean()

test["predicted_orders"] = round(prediction)

# ==========================================
# STEP 6: MODEL EVALUATION
# ==========================================

test["absolute_error"] = (
    test["night_orders"] - test["predicted_orders"]
).abs()

mae = test["absolute_error"].mean()

mape = (
    test["absolute_error"] / test["night_orders"]
).mean() * 100

print("\n--- Model Evaluation ---")
print(test)

print("\nMAE:", round(mae, 2))
print("MAPE:", round(mape, 2), "%")

# ==========================================
# STEP 7: FOUR-WEEK FORECAST
# ==========================================

forecast_value = round(
    weekly_demand["night_orders"].tail(3).mean()
)

last_week = weekly_demand["week_ending"].iloc[-1]

forecast = pd.DataFrame({
    "week_ending": pd.date_range(
        start=last_week + pd.Timedelta(days=7),
        periods=4,
        freq="W-SUN"
    ),
    "forecast_night_orders": [forecast_value] * 4
})

print("\n--- Four-Week Forecast ---")
print(forecast)

# ==========================================
# STEP 8: SAVE RESULTS
# ==========================================

Path("results").mkdir(exist_ok=True)

weekly_demand.to_csv(
    "results/bonus2_weekly_demand.csv",
    index=False
)

forecast.to_csv(
    "results/bonus2_night_forecast.csv",
    index=False
)

print("\nBonus 2 results saved successfully!")