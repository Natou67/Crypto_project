from fastapi import FastAPI
from pymongo import MongoClient
import pandas as pd
import joblib

# =========================
# CONFIG
# =========================

MONGO_URI = "mongodb://datascientest:dst123@localhost:27017"
DB_NAME = "crypto_db"
COLLECTION_NAME = "price_streaming"

MODEL_PATH = "random_forest_model.pkl"
FEATURES = ["open", "high", "low", "price", "volume"]

# =========================
# INIT
# =========================

app = FastAPI()

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
col = db[COLLECTION_NAME]

model = joblib.load(MODEL_PATH)


# =========================
# ENDPOINT: /predict
# =========================

@app.get("/predict")
def predict():
    latest = col.find_one(sort=[("timestamp_open", -1)])
    if latest is None:
        return {"error": "No data in MongoDB"}

    df = pd.DataFrame([latest])
    X = df[FEATURES]
    pred = int(model.predict(X)[0])

    return {
        "timestamp_open": latest["timestamp_open"],
        "prediction": pred
    }


# =========================
# ENDPOINT: /stats
# =========================

@app.get("/stats")
def stats():
    df = pd.DataFrame(list(col.find()))
    if df.empty:
        return {"error": "No data in MongoDB"}

    return {
        "min_price": float(df["price"].min()),
        "max_price": float(df["price"].max()),
        "mean_price": float(df["price"].mean()),
        "count": int(len(df)),
        "avg_volume": float(df["volume"].mean())
    }


# =========================
# ENDPOINT: /charts
# =========================

@app.get("/charts")
def charts():
    df = pd.DataFrame(list(col.find()))
    if df.empty:
        return {"error": "No data in MongoDB"}

    df["timestamp_open"] = pd.to_datetime(df["timestamp_open"], unit="ms")

    return {
        "timestamps": df["timestamp_open"].astype(str).tolist(),
        "prices": df["price"].tolist(),
        "volumes": df["volume"].tolist()
    }
