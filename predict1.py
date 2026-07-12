import pandas as pd
from pymongo import MongoClient
import joblib

# =========================
# CONFIG
# =========================

MONGO_URI = "mongodb://datascientest:dst123@localhost:27017"
DB_NAME = "crypto_db"
COLLECTION_NAME = "price_streaming"

#MODEL_PATH = "model.pkl"

MODEL_PATH = "random_forest_model.pkl"

FEATURES = ["open", "high", "low", "price", "volume"]


# =========================
# LOAD MODEL
# =========================

print("Loading model...")
model = joblib.load(MODEL_PATH)


# =========================
# CONNECT TO MONGO
# =========================

print("Connecting to MongoDB...")
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]


# =========================
# GET LATEST STREAM DATA
# =========================

print("Fetching latest streaming data...")

latest_doc = collection.find_one(
    sort=[("timestamp_open", -1)]
)

if latest_doc is None:
    raise ValueError("No streaming data found in MongoDB!")


# =========================
# PREPARE DATAFRAME
# =========================

df = pd.DataFrame([latest_doc])

X = df[FEATURES]

print("Input data:")
print(X)


# =========================
# MAKE PREDICTION
# =========================

prediction =int( model.predict(X)[0])

print("\nPrediction result:", prediction)


# =========================
# SAVE PREDICTION BACK TO MONGO
# =========================

result_doc = {
    "timestamp_open": latest_doc["timestamp_open"],
    "prediction": prediction
}

db["predictions"].insert_one(result_doc)

print("\nPrediction saved to MongoDB collection 'predictions'.")
