import datetime
from binance.client import Client
import pandas as pd
from sqlalchemy import create_engine, text

# ---------------------------------------------------------
# CONFIGURATION POSTGRESQL
# ---------------------------------------------------------
DATABASE_URL = "postgresql://daniel:datascientest@localhost:5432/crypto_db5"

engine = create_engine(DATABASE_URL)

# ---------------------------------------------------------
# CREATE TABLE IF NOT EXISTS
# ---------------------------------------------------------
with engine.connect() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS data_history (
            id SERIAL PRIMARY KEY,
            market VARCHAR(20),
            timestamp_open BIGINT,
            open FLOAT,
            high FLOAT,
            low FLOAT,
            price FLOAT,
            volume FLOAT,
            timestamp_close BIGINT
        );
    """))
    conn.commit()


# ---------------------------------------------------------
# FETCH + CLEAN FUNCTION (5-MINUTE CANDLES)
# ---------------------------------------------------------
def fetch_and_clean_history(symbol, start_date, end_date):

    client_binance = Client()
    clean_symbol = symbol.upper().replace("-", "")

    # Fetch 5-minute klines directly from Binance
    klines = client_binance.get_historical_klines(
        symbol=clean_symbol,
        interval=Client.KLINE_INTERVAL_5MINUTE,
        start_str=str(start_date),
        end_str=str(end_date)
    )

    # Convert to DataFrame
    df = pd.DataFrame(klines, columns=[
        'Open Time', 'Open', 'High', 'Low', 'Close', 'Volume',
        'Close Time', 'Quote Asset Volume', 'Number of Trades',
        'Taker Buy Base Asset Volume', 'Taker Buy Quote Asset Volume', 'Ignore'
    ])

    if df.empty:
        print("No data received from Binance.")
        return

    # Clean + convert datatypes
    df_clean = pd.DataFrame()
    df_clean['market'] = [clean_symbol] * len(df)
    df_clean['timestamp_open'] = df['Open Time'].astype(int)
    df_clean['open'] = df['Open'].astype(float)
    df_clean['high'] = df['High'].astype(float)
    df_clean['low'] = df['Low'].astype(float)
    df_clean['price'] = df['Close'].astype(float)
    df_clean['volume'] = df['Volume'].astype(float)
    df_clean['timestamp_close'] = df['Close Time'].astype(int)

    # Insert into PostgreSQL
    df_clean.to_sql('data_history', con=engine, if_exists='append', index=False)

    print(f"Insertion réussie de {len(df_clean)} lignes (5m candles) pour {clean_symbol} dans PostgreSQL !")


# ---------------------------------------------------------
# RUN
# ---------------------------------------------------------
end = datetime.datetime.now()
start = end - datetime.timedelta(days=180)

start_ms = int(start.timestamp() * 1000)
end_ms = int(end.timestamp() * 1000)

fetch_and_clean_history("BTC-USDT", start_ms, end_ms)
