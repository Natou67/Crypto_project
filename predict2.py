# predict.py
import pandas as pd
import joblib

MODEL_PATH = "random_forest_model.pkl"
FEATURES = ["open", "high", "low", "price", "volume"]

# Load model once when the module is imported
model = joblib.load(MODEL_PATH)

def make_prediction(latest_doc: dict) -> int:
    """
    Takes the latest MongoDB document and returns a prediction.
    """
    df = pd.DataFrame([latest_doc])
    X = df[FEATURES]
    pred = int(model.predict(X)[0])
    return pred
