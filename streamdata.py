import pymongo
import websocket
import json

# connect python with mongodb.
# to ensure us that mongodb will be
# open when we start the flux with binance in streaming

goal_market = "BTC-USDT"

client = pymongo.MongoClient("mongodb://datascientest:dst123@localhost:27017/")
db = client["crypto_db"]  # we create a db in mongodb "crypto.."

collection = db["price_streaming"]

# for each market the url is like different.
# so we create a function which will adapt the url link for the market each time
# this function take the market name as parameter
def create_stream_url(symbol):
    # we clean the market name for the API
    clean_symbol = symbol.lower().replace("-", "")
    return f"wss://stream.binance.com:9443/ws/{clean_symbol}@kline_1m"

# generic data retrieval function
def clean_data(data_to_clean):
    file_clean = {
        "market": data_to_clean["k"]["s"],
        "timestamp_open": int(data_to_clean["k"]["t"]),
        "open": float(data_to_clean["k"]["o"]),   # price at the open
        "high": float(data_to_clean["k"]["h"]),   # high price
        "low": float(data_to_clean["k"]["l"]),    # low price
        "price": float(data_to_clean["k"]["c"]),  # price at the close
        "volume": float(data_to_clean["k"]["v"]), # volume
        "timestamp_close": int(data_to_clean["k"]["T"])
    }
    return file_clean

# we define a function to take info flux of binance(streaming) and clean then if
# there is a market.
def on_message(ws, message):
    evenement = json.loads(message)

    # we check if the structure is ok before continue
    if "k" in evenement:
        # now just store the kline if the close is also there
        if evenement["k"]["x"]:
            data_clean = clean_data(evenement)
            collection.insert_one(data_clean)

# starting point
# we connect python with the streaming in Binance

url_finale = create_stream_url(goal_market)

ws = websocket.WebSocketApp(url_finale, on_message=on_message)
ws.run_forever()
