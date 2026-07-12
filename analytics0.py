import pandas as pd
from pymongo import MongoClient
import matplotlib.pyplot as plt


client = MongoClient("mongodb://datascientest:dst123@localhost:27017")
db = client["crypto_db"]
col = db["price_streaming"]

# Load data
df = pd.DataFrame(list(col.find()))

# Convert timestamps
df["timestamp_open"] = pd.to_datetime(df["timestamp_open"], unit="ms")

# Basic stats
stats = {
    "min_price": df["price"].min(),
    "max_price": df["price"].max(),
    "mean_price": df["price"].mean(),
    "count": len(df)
}

print(stats)

# Plot
plt.plot(df["timestamp_open"], df["price"])
plt.title("BTC Price Over Time")
plt.savefig("price_chart.png")
