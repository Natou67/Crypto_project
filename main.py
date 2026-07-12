import pymongo
import pandas as pd
from analytics import fetch_recent_data, calculate_key_metrics, engine
from predict import make_prediction
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List




app = FastAPI(title="Crypto Bot API")

# MongoDB connection
client = pymongo.MongoClient("mongodb://datascientest:dst123@localhost:27017/")
db = client["crypto_db"]
collection = db["price_streaming"]

@app.post("/predict")
def get_prediction():

    # Load last 25 candles from MongoDB
    df = pd.DataFrame(list(
        collection.find().sort("timestamp_open", 1)
    ))

    if len(df) < 25:
        return {
            "status": "Error",
            "message": f"Not enough candles in DB ({len(df)}/25)"
        }

    df_live = df.tail(25).reset_index(drop=True)

    # Run prediction
    result = make_prediction(df_live)

    return {
        "status": "Success",
        "prediction_data": result
    }

@app.get("/stats")
def get_market_stats(days: int = Query(default=7, ge=1, le=30)):
    """
    Endpoint to retrieve key financial metrics for a specific number of past days.
    - **days**: Number of days of historical data to analyze (default: 7, min: 1, max: 30)
    """
    # Fetch recent raw data using the centralized engine
    df = fetch_recent_data(days=days, engine=engine)
    
    # Check if the database query returned an empty DataFrame or failed
    if df.empty:
        raise HTTPException(
            status_code=404, 
            detail=f"No market data found for the last {days} days."
        )
    
    # Calculate financial KPIs using the clean DataFrame
    metrics = calculate_key_metrics(df)
    
    # Return the results as a clean JSON response
    return metrics