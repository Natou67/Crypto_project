import pandas as pd
from pymongo import MongoClient
import matplotlib.pyplot as plt

# =========================
# CONFIG
# =========================

MONGO_URI = "mongodb://datascientest:dst123@localhost:27017"
DB_NAME = "crypto_db"
COLLECTION_NAME = "price_streaming"


def load_data():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    col = db[COLLECTION_NAME]
    df = pd.DataFrame(list(col.find()))
    if df.empty:
        raise ValueError("No data in MongoDB")
    df["timestamp_open"] = pd.to_datetime(df["timestamp_open"], unit="ms")
    return df


def compute_stats(df: pd.DataFrame):
    return {
        "min_price": df["price"].min(),
        "max_price": df["price"].max(),
        "mean_price": df["price"].mean(),
        "count": len(df),
        "avg_volume": df["volume"].mean()
    }


def plot_price(df: pd.DataFrame, out_path: str = "price_chart.png"):
    plt.figure(figsize=(10, 4))
    plt.plot(df["timestamp_open"], df["price"])
    plt.title("BTCUSDT Price Over Time")
    plt.xlabel("Time")
    plt.ylabel("Price")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


if __name__ == "__main__":
    df = load_data()
    stats = compute_stats(df)
    print("Stats:", stats)
    plot_price(df)
    print("Chart saved to price_chart.png")
