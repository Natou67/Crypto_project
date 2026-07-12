# main.py
from fastapi import FastAPI
from analytics2 import load_data, compute_stats
from predict2 import make_prediction

app = FastAPI()

# =========================
# ENDPOINT: /predict
# =========================

@app.get("/predict")
def predict():
    df = load_data()
    latest = df.iloc[-1].to_dict()   # letzte Kerze aus MongoDB
    pred = make_prediction(latest)

    return {
        "timestamp_open": latest["timestamp_open"],
        "prediction": pred
    }

# =========================
# ENDPOINT: /stats
# =========================

@app.get("/stats")
def stats():
    df = load_data()
    stats = compute_stats(df)
    return stats

# =========================
# ENDPOINT: /charts
# =========================

@app.get("/charts")
def charts():
    df = load_data()

    return {
        "timestamps": df["timestamp_open"].astype(str).tolist(),
        "prices": df["price"].tolist(),
        "volumes": df["volume"].tolist()
    }
