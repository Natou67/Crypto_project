import streamlit as st
import requests
import pandas as pd

API_BASE = "http://localhost:8000"

st.title("Crypto Dashboard")

# =========================
# STATS
# =========================

stats_resp = requests.get(f"{API_BASE}/stats")
stats = stats_resp.json()

if "error" in stats:
    st.error(stats["error"])
else:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Min Price", f"{stats['min_price']:.2f}")
    col2.metric("Max Price", f"{stats['max_price']:.2f}")
    col3.metric("Mean Price", f"{stats['mean_price']:.2f}")
    col4.metric("Candles", stats["count"])

# =========================
# CHARTS
# =========================

charts_resp = requests.get(f"{API_BASE}/charts")
charts = charts_resp.json()

if "error" in charts:
    st.error(charts["error"])
else:
    df = pd.DataFrame({
        "timestamp": charts["timestamps"],
        "price": charts["prices"],
        "volume": charts["volumes"]
    })
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    st.subheader("Price over time")
    st.line_chart(df.set_index("timestamp")["price"])

    st.subheader("Volume over time")
    st.bar_chart(df.set_index("timestamp")["volume"])

# =========================
# PREDICTION
# =========================

pred_resp = requests.get(f"{API_BASE}/predict")
pred = pred_resp.json()

st.subheader("Latest Prediction")
st.json(pred)
