from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import pandas as pd

# our magic moment, we import the prediction function from predict.py
from predict import make_prediction
from analytics0 import calculate_trade_metrics

app = FastAPI(title="Crypto Bot API")

@app.get("/")
def read_root():
    return {"message": "Welcome to the API of our Crypto Bot!"}

# Schema for one single candle
class KlineData(BaseModel):
    timestamp_open: int
    market: str
    open: float
    high: float
    low: float
    price: float
    volume: float

# Endpoint of Prediction
@app.post("/predict")
def get_prediction(data: List[KlineData]):
    
    # Convert incoming JSON candles into a DataFrame
    klines_dict = [kline.model_dump() for kline in data]
    df_live = pd.DataFrame(klines_dict)
    
    # We send the DataFrame to predict.py. 
    # It will handle indicators, scaling, and the model by itself!
    result = make_prediction(df_live)
    
    # Return the clean result to the client
    return {
        "status": "Success",
        "prediction_data": result
    }
"""

# Schema to receive the history of trade
class TradeHistory(BaseModel):
    trade_id: str
    market: str
    entry_price: float
    exit_price: float
    profit_loss: float  # Positive if gain, negative if loss
    is_win: bool

@app.post("/stats")
def get_bot_analytics(trades: List[TradeHistory]):
    
    # Endpoint that accepts the bot's trade history and returns performance metrics.
    
    # Convert Pydantic objects to a raw list of dictionaries
    trades_raw_list = [trade.model_dump() for trade in trades]
    
    # Call our analytics logic
    metrics = calculate_trade_metrics(trades_raw_list)
    
    return {
        "status": "Success",
        "performance_report": metrics
    }
"""