import streamlit as st
import requests

st.title("📊 Historical Analytics & Performance")
st.subheader("Analyze historical trends and predicted earnings")

# Inputs for the stats query parameters
market_stats = st.selectbox("Select Market to Analyze:", ["BTCUSDT", "ETHUSDT", "BNBUSDT"])
days = st.slider("Select Timeframe (Days):", min_value=1, max_value=30, value=7)

