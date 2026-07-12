from binance.client import Client
import pandas as pd
import datetime
from pymongo import MongoClient



# -----------------------------
# Binance API
# -----------------------------
client = Client()   # no API key needed for public klines

symbol = 'BTCUSDT'
start_time = datetime.datetime(2024, 3, 15)
end_time = datetime.datetime(2024, 6, 15)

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
df = df.drop(columns=['quoteVolume', 'takerBuyBase', 'takerBuyQuote', 'ignore','trades'])
df['symbol'] = symbol

# CLEAN DATA

def clean_klines(df: pd.DataFrame) -> pd.DataFrame:
    # Convert timestamps from ms → datetime
    df['openTime'] = pd.to_datetime(df['openTime'], unit='ms')
    df['closeTime'] = pd.to_datetime(df['closeTime'], unit='ms')

    # Convert numeric columns from strings → float
    numeric_cols = [
          'open', 'high', 'low', 'close', 'volume'
       
    ]

    df[numeric_cols] = df[numeric_cols].astype(float)

    # Convert trades to integer
    #df['trades'] = df['trades'].astype(int)

   

    # Remove duplicates 
    df = df.drop_duplicates(subset=['openTime'])

   
    df = df.sort_values('openTime')


    df = df.reset_index(drop=True)

    return df

df = clean_klines(df)

# -----------------------------
# MongoDB
# -----------------------------
mongo = MongoClient("mongodb://datascientest:dst123@localhost:27017/")
db = mongo["crypto_finale"]
collection = db["BTCUSDT_1m"]


# Convert DataFrame to list of dicts
records = df.to_dict("records")

# Insert into MongoDB
collection.insert_many(records)

print("Data cleaned and saved to MongoDB successfully!")
