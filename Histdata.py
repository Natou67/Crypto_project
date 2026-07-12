from binance.client import Client
import pandas as pd
import datetime
from pymongo import MongoClient

# -----------------------------
# Binance API
# -----------------------------
api_key = 'your_api_key'
api_secret = 'your_api_secret'

client = Client(api_key, api_secret)

symbol = 'BTCUSDT'

start_time = datetime.datetime(2024, 3, 15, 0, 0, 0)
end_time = datetime.datetime(2026, 1, 15, 0, 0, 0)

klines = client.get_historical_klines(
    symbol=symbol,
    interval=Client.KLINE_INTERVAL_1MINUTE,
    start_str=str(start_time),
    end_str=str(end_time)
)

# -----------------------------
# Convert to DataFrame
# -----------------------------
columns = [
    'openTime', 'open', 'high', 'low', 'close', 'volume',
    'closeTime', 'quoteVolume', 'trades',
    'takerBuyBase', 'takerBuyQuote', 'ignore'
]

df = pd.DataFrame(klines, columns=columns)

df['symbol'] = symbol
df['interval'] = '1m'

# -----------------------------
# MongoDB
# -----------------------------
mongo = MongoClient("mongodb://datascientest:dst123@localhost:27017")
collection = mongo["market_data"]["klines"]

# Insert into MongoDB
collection.insert_many(df.to_dict(orient="records"))

print("Done — data saved to MongoDB.")
