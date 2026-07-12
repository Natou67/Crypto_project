import datetime
import time
from binance.client import Client
import pandas as pd
from sqlalchemy import create_engine, text

# POSTGRESQL CONFIGURATION
DATABASE_URL = "postgresql://daniel:datascientest@localhost:5432/crypto_db"
engine = create_engine(DATABASE_URL)

# Ensure table exists with appropriate data types before fetching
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
     
    conn.execute(text("TRUNCATE TABLE data_history;"))
    conn.commit()

def fetch_and_clean_history(symbol, start_date_ms, end_date_ms):
    """Fetches historical 1m klines from Binance in chunks and appends them to PostgreSQL."""
    client_binance = Client()  # Anonymous connection
    
    # CRITICAL FIX 1: Binance Rest API requires UPPERCASE symbols (e.g., BTCUSDT)
    binance_symbol = symbol.upper().replace("-", "")
    
    # Define 30-day chunks in milliseconds to protect memory and avoid API timeouts
    chunk_size_ms = 30 * 24 * 60 * 60 * 1000  
    current_start = start_date_ms

    print(f"[*] Starting historical data download for {binance_symbol}...")

    while current_start < end_date_ms:
        current_end = min(current_start + chunk_size_ms, end_date_ms)
        
        print(f" -> Fetching chunk from {datetime.datetime.fromtimestamp(current_start/1000)} "
              f"to {datetime.datetime.fromtimestamp(current_end/1000)}...")
        
        try:
            klines = client_binance.get_historical_klines(
                symbol=binance_symbol,
                interval=Client.KLINE_INTERVAL_1MINUTE,
                start_str=str(current_start),
                end_str=str(current_end)
            )
            
            if not klines:
                current_start = current_end
                continue

            # Load into raw DataFrame
            df = pd.DataFrame(klines, columns=[
                'Open Time', 'Open', 'High', 'Low', 'Close', 'Volume', 
                'Close Time', 'Quote Asset Volume', 'Number of Trades', 
                'Taker Buy Base Asset Volume', 'Taker Buy Quote Asset Volume', 'Ignore'
            ])
            
            # Format and clean data to match our schema
            df_clean = pd.DataFrame()
            df_clean['market'] = [binance_symbol] * len(df)
            df_clean['timestamp_open'] = df['Open Time'].astype(int)
            df_clean['open'] = df['Open'].astype(float)
            df_clean['high'] = df['High'].astype(float)
            df_clean['low'] = df['Low'].astype(float)
            df_clean['price'] = df['Close'].astype(float)
            df_clean['volume'] = df['Volume'].astype(float)
            df_clean['timestamp_close'] = df['Close Time'].astype(int)
            
            # Append chunk directly to PostgreSQL table
            df_clean.to_sql('data_history', con=engine, if_exists='append', index=False)
            print(f"    Successfully inserted {len(df_clean)} rows.")
            
            # Polite pause to respect Binance API rate limits
            time.sleep(0.5)
            
        except Exception as e:
            print(f"    [Error] Failed to fetch or save chunk: {e}")
            # Optional: break or retry depending on preference
        
        # Move to the next chunk
        current_start = current_end

    print("[*] Historical data load complete!")

# SCRIPT EXECUTION
end_dt = datetime.datetime.now()
start_dt = end_dt - datetime.timedelta(days=180)  # 6 months history target

# Convert Python datetimes to millisecond UNIX timestamps
start_ms = int(start_dt.timestamp() * 1000)
end_ms = int(end_dt.timestamp() * 1000)

fetch_and_clean_history("BTC-USDT", start_ms, end_ms)

# def fetch_daily_incremental(symbol):
#     client_binance = Client()
#     binance_symbol = symbol.upper().replace("-", "")
    
#     # we take the 15 last minutes
#     end_dt = datetime.datetime.now()
#     start_dt = end_dt - datetime.timedelta(minutes=15)
    
#     start_ms = int(start_dt.timestamp() * 1000)
#     end_ms = int(end_dt.timestamp() * 1000)
    
#     print(f"[*] [BATCH] Fetching daily update for {binance_symbol} from {start_dt} to {end_dt}...")
    
#     try:
#         klines = client_binance.get_historical_klines(
#             symbol=binance_symbol,
#             interval=Client.KLINE_INTERVAL_1MINUTE,
#             start_str=str(start_ms),
#             end_str=str(end_ms)
#         )
        
#         if not klines:
#             print("[*] No new data found.")
#             return

#         df = pd.DataFrame(klines, columns=[
#             'Open Time', 'Open', 'High', 'Low', 'Close', 'Volume', 
#             'Close Time', 'Quote Asset Volume', 'Number of Trades', 
#             'Taker Buy Base Asset Volume', 'Taker Buy Quote Asset Volume', 'Ignore'
#         ])
        
#         df_clean = pd.DataFrame()
#         df_clean['market'] = [binance_symbol] * len(df)
#         df_clean['timestamp_open'] = df['Open Time'].astype(int)
#         df_clean['open'] = df['Open'].astype(float)
#         df_clean['high'] = df['High'].astype(float)
#         df_clean['low'] = df['Low'].astype(float)
#         df_clean['price'] = df['Close'].astype(float)
#         df_clean['volume'] = df['Volume'].astype(float)
#         df_clean['timestamp_close'] = df['Close Time'].astype(int)
        
#         # Insertion en mode append (incrémentation dans PostgreSQL)
#         df_clean.to_sql('data_history', con=engine, if_exists='append', index=False)
#         print(f"[*] [BATCH] Successfully inserted {len(df_clean)} new rows into data_history.")
        
#     except Exception as e:
#         print(f"[Error] Batch pipeline failed: {e}")

# if __name__ == "__main__":
#     fetch_daily_incremental("BTC-USDT")