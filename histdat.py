import requests
import zipfile
import os
import pandas as pd
from pymongo import MongoClient, ASCENDING
from datetime import datetime

# =========================
# CONFIG
# =========================

SYMBOL = "BTCUSDT"
INTERVAL = "1m"
MONTH = "2024-01"

ZIP_URL = f"https://data.binance.vision/data/spot/monthly/klines/{SYMBOL}/{INTERVAL}/{SYMBOL}-{INTERVAL}-{MONTH}.zip"

DOWNLOAD_PATH = "data.zip"
EXTRACT_PATH = "./data"

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "market_data"
COLLECTION_NAME = "klines"

BATCH_SIZE = 5000


# =========================
# MONGO SETUP
# =========================

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# Unique index gegen Duplikate
collection.create_index(
    [("symbol", ASCENDING), ("interval", ASCENDING), ("openTime", ASCENDING)],
    unique=True
)


# =========================
# DOWNLOAD ZIP
# =========================

def download_zip(url, output_path):
    print("Downloading...")
    r = requests.get(url, stream=True)
    r.raise_for_status()

    with open(output_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)

    print("Download done.")


# =========================
# EXTRACT ZIP
# =========================

def extract_zip(zip_path, extract_to):
    print("Extracting...")
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(extract_to)
    print("Extract done.")


# =========================
# PARSE + IMPORT
# =========================

def import_csv_to_mongo(csv_file):
    print("Importing to MongoDB...")

    df = pd.read_csv(csv_file, header=None)

    batch = []

    for row in df.itertuples(index=False):

        doc = {
            "symbol": SYMBOL,
            "interval": INTERVAL,

            "openTime": datetime.utcfromtimestamp(row[0] / 1000),
            "open": float(row[1]),
            "high": float(row[2]),
            "low": float(row[3]),
            "close": float(row[4]),
            "volume": float(row[5]),

            "closeTime": datetime.utcfromtimestamp(row[6] / 1000),
            "trades": int(row[8]),
        }

        batch.append(doc)

        if len(batch) >= BATCH_SIZE:
            try:
                collection.insert_many(batch, ordered=False)
            except Exception as e:
                print("Batch insert warning:", e)

            batch.clear()

    # Rest speichern
    if batch:
        try:
            collection.insert_many(batch, ordered=False)
        except Exception as e:
            print("Final batch warning:", e)

    print("Import finished.")


# =========================
# MAIN
# =========================

def main():
    download_zip(ZIP_URL, DOWNLOAD_PATH)
    extract_zip(DOWNLOAD_PATH, EXTRACT_PATH)

    # CSV finden
    files = os.listdir(EXTRACT_PATH)
    csv_file = [f for f in files if f.endswith(".csv")][0]
    csv_path = os.path.join(EXTRACT_PATH, csv_file)

    import_csv_to_mongo(csv_path)


if __name__ == "__main__":
    main()