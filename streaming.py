import pymongo
import websocket
import json
import requests

goal_market = "BTC-USDT"

# Secure Mongo connection with credentials
client = pymongo.MongoClient("mongodb://datascientest:dst123@localhost:27017/")
db = client["crypto_db"] # we create a db in mongodb "crypto.."
collection = db["price_streaming"]


#for each market the url is like different.
#so we create a function which will adapt the url link for the market each time
#this function take the market name as parameter
def create_stream_url(symbol):
    clean_symbol = symbol.lower().replace("-", "")
    return f"wss://stream.binance.com:9443/ws/{clean_symbol}@kline_1m"

# generic data retrieval function
def clean_data(data_to_clean):
    return {
        "market": data_to_clean["k"]["s"],
        "timestamp_open": int(data_to_clean["k"]["t"]),
        "open": float(data_to_clean["k"]["o"]),
        "high": float(data_to_clean["k"]["h"]),
        "low": float(data_to_clean["k"]["l"]),
        "price": float(data_to_clean["k"]["c"]),
        "volume": float(data_to_clean["k"]["v"]),
        "timestamp_close": int(data_to_clean["k"]["T"])
    }


# we define a function to take info flux of binance(streaming) and clean then if 
# there is a market.
def on_message(ws, message):
    evenement = json.loads(message)
    
    # we check if the structure is ok before continue
    if "k" in evenement:

        # now just store the kline if the close is also there 
        if evenement["k"]["x"]:  # Candle closed!
            data_clean = clean_data(evenement)
            
	    # store the data in MongoDB
            # Use upsert at the place of insert_one to avoid duplicate candles on    reconnection
            collection.update_one(
                {
                    "market": data_clean["market"], 
                    "timestamp_open": data_clean["timestamp_open"]
                },
                {"$set": data_clean},
                upsert=True
            )
            
            # Fetch the last 50 candles to satisfy indicators requirement
            last_50_candles = list(collection.find().sort("timestamp_open", -1).limit(50))
            
            # Cold Start Protection. To make sure that we will have at least 50 candles
            if len(last_50_candles) < 50:
                print(f"[*] Warming up database... ({len(last_50_candles)}/50 candles collected). Waiting for more data.")
                return  # We stop here and don't call FastAPI yet
                
            # Put them back in chronological order
            last_50_candles.reverse()
            
            # Remove MongoDB internal IDs
            for candle in last_50_candles:
                candle.pop("_id", None)
                
            # Send the batch to FastAPI for prediction
            try:
                response = requests.post("http://localhost:8000/predict", json=last_50_candles)
                if response.status_code == 200:
                    print("Prediction Signal:", response.json())
                else:
                    print(f"API returned error {response.status_code}: {response.text}")
            except Exception as e:
                print(f"FastAPI offline or error: {e}")

# Starting Point
# we connect python with the streaming in Binance
url_finale = create_stream_url(goal_market)
ws = websocket.WebSocketApp(url_finale, on_message=on_message)
ws.run_forever()