from pymongo import MongoClient
import pandas as pd

client = MongoClient("mongodb://datascientest:dst123@localhost:27017")
db = client["crypto_db"]
col = db["price_streaming"]

def get_latest_candles(n=100):
    docs = col.find().sort("timestamp_open", -1).limit(n)
    return pd.DataFrame(list(docs))
