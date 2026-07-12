import pandas as pd
import joblib

# Load model and scaler
model = joblib.load("crypto_model.joblib")
scaler = joblib.load("crypto_scaler.joblib")

# ---------------------------------------------------------
# FEATURE ENGINEERING – EXACTLY THE SAME AS TRAINING
# ---------------------------------------------------------
def prepare_realtime_data(df):
    df = df.copy()

    # Ensure ID exists
    if "id" not in df.columns:
        df["id"] = range(len(df))

    # 1. EMA
    df["ema_20"] = df["price"].ewm(span=20, adjust=False).mean()
    df["ema_50"] = df["price"].ewm(span=50, adjust=False).mean()

    # 2. MACD
    ema12 = df["price"].ewm(span=12, adjust=False).mean()
    ema26 = df["price"].ewm(span=26, adjust=False).mean()
    df["MACD_12_26_9"] = ema12 - ema26
    df["MACDs_12_26_9"] = df["MACD_12_26_9"].ewm(span=9, adjust=False).mean()
    df["MACDh_12_26_9"] = df["MACD_12_26_9"] - df["MACDs_12_26_9"]

    # 3. Bollinger Bands
    df["BBM_20_2.0"] = df["price"].rolling(20).mean()
    df["BBSTD"] = df["price"].rolling(20).std()
    df["BBU_20_2.0"] = df["BBM_20_2.0"] + 2 * df["BBSTD"]
    df["BBL_20_2.0"] = df["BBM_20_2.0"] - 2 * df["BBSTD"]

    # 4. ATR
    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["price"].shift(1)).abs()
    low_close = (df["low"] - df["price"].shift(1)).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df["atr"] = tr.rolling(14).mean()

    # 5. RSI
    delta = df["price"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    df["rsi"] = 100 - (100 / (1 + rs))

    # 6. Returns + Volume Momentum
    df["returns"] = df["price"].pct_change()
    df["vol_momentum"] = df["volume"] / df["volume"].rolling(5).mean()

    # Remove NaN rows
    df = df.dropna().reset_index(drop=True)

    # EXACT 19 FEATURES IN EXACT ORDER
    cols = [
        "id", "open", "high", "low", "price", "volume",
        "ema_20", "ema_50",
        "MACD_12_26_9", "MACDs_12_26_9", "MACDh_12_26_9",
        "BBM_20_2.0", "BBSTD", "BBU_20_2.0", "BBL_20_2.0",
        "atr", "rsi", "returns", "vol_momentum"
    ]

    return df[cols].tail(1)


# ---------------------------------------------------------
# PREDICTION FUNCTION – RETURNS ALL 5 FIELDS
# ---------------------------------------------------------
def make_prediction(raw_df):
    X = prepare_realtime_data(raw_df)

    if X.empty:
        return {"error": "Not enough data to compute indicators"}

    # Scale features
    X_scaled = scaler.transform(X)

    # Predictions
    pred = int(model.predict(X_scaled)[0])
    prob = float(model.predict_proba(X_scaled)[0][1])

    # Decision rule
    CONFIDENCE_THRESHOLD = 0.65
    action = "BUY" if (pred == 1 and prob > CONFIDENCE_THRESHOLD) else "HOLD/SELL"

    # Metadata
    market = raw_df["market"].iloc[-1] if "market" in raw_df.columns else "UNKNOWN"
    timestamp = raw_df["timestamp_open"].iloc[-1] if "timestamp_open" in raw_df.columns else "UNKNOWN"

    return {
        "market": market,
        "timestamp": str(timestamp),
        "raw_prediction": pred,
        "buy_probability": round(prob, 4),
        "recommended_action": action
    }

