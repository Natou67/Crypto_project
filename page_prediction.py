import streamlit as st
import requests  # Tool used to send HTTP requests to our FastAPI

# Web page configuration and titles
st.title("🔮 Live Market Prediction")
st.subheader("Enter market data to get a live model prediction")

# Creating the user input form
# this will be as a dropdown Box
market = st.selectbox("Select Market:", ["BTCUSDT", "ETHUSDT", "BNBUSDT"])

col1, col2 = st.columns(2)  # Splitting the inputs into two clean columns

with col1:
    open_price = st.number_input("Open Price ($)", value=64200.0)
    high_price = st.number_input("High Price ($)", value=64800.0)

with col2:
    low_price = st.number_input("Low Price ($)", value=64100.0)
    close_price = st.number_input("Close Price ($)", value=64500.0)

volume = st.number_input("Trading Volume", value=12500.0)

# 3Action button trigger
if st.button("Run Model Analysis"):
    
    # Packaging the inputs into the exact JSON format expected by MarketData payload
    payload = {
        "market": market,
        "open": open_price,
        "high": high_price,
        "low": low_price,
        "price": close_price,
        "volume": volume
    }
    
    # Endpoint URL pointing to your FastAPI local server
    api_url = "http://127.0.0.1:8000/predict"
    
    # Sending the POST request to the API
    response = requests.post(api_url, json=payload)
    
    if response.status_code == 200:
        # Extracting results from the API JSON response
        result = response.json()
        decision = result["decision"]
        probability = result["probability"]
        
        # 4. Visual display of the model decision
        if decision == "BUY":
            st.success(f"🟢 Model Decision: {decision} (Confidence: {probability})")
        else:
            st.error(f"🔴 Model Decision: {decision} (Confidence: {probability})")
    else:
        st.warning("Unable to contact the API server. Please check your connection.")