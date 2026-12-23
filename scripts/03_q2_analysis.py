
import pandas as pd

# Load orders since launch
df = pd.read_csv("data/processed/orders_since_launch.csv")

# Standardize city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram"
}

df["city"] = (
    df["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
    .fillna(df["city"])
)

# Include delivered orders and their separate refund rows
df = df[df["status"].isin(["DELIVERED", "REFUNDED"])].copy()

# Calculate net GMV by city
city_gmv = (
    df.groupby("city")["gmv"]
    .sum()
    .reset_index(name="net_gmv")
    .sort_values("net_gmv", ascending=False)
)

city_gmv["rank"] = range(1, len(city_gmv) + 1)

print("\n--- Q2: Net GMV by City Since Launch ---")
print(city_gmv.to_string(index=False))

print("\nTotal Net GMV:", round(city_gmv["net_gmv"].sum(), 2))

# Save results
city_gmv.to_csv("data/processed/q2_net_gmv_by_city.csv", index=False)

print("\nQ2 results saved successfully!")
