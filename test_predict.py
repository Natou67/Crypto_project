import pandas as pd
from predict import make_prediction

# Create a fake candle dataset with the required columns
data = {
    "id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25],
    "open": [100]*25,
    "high": [105]*25,
    "low": [95]*25,
    "price": [100 + i*0.1 for i in range(25)],
    "volume": [1000]*25,
    "market": ["BTCUSDT"]*25,
    "timestamp_open": ["2024-01-01 00:00:00"]*25,
}

df = pd.DataFrame(data)

# Call your prediction function
result = make_prediction(df)

print(result)
