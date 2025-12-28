"""
Engineer technical indicators for cryptocurrency analysis.
Calculates moving averages, RSI, volatility, and trend signals.
Input: data/cleaned_historical_2025.csv
Output: data/featured_historical_2025.csv
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path

# Configuration
DATA_DIR = "data"
INPUT_FILE = f"{DATA_DIR}/cleaned_historical_2025.csv"
OUTPUT_FILE = f"{DATA_DIR}/featured_historical_2025.csv"
LOG_FORMAT = "%(asctime)s - [%(levelname)s] - %(message)s"

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, datefmt='%Y-%m-%d %H:%M:%S')

MA_WINDOWS = [7, 30]
RSI_WINDOW = 14
VOLATILITY_WINDOW = 7


def load_data():
    """Load cleaned data."""
    try:
        logging.info(f"→ Loading: {INPUT_FILE}")
        df = pd.read_csv(INPUT_FILE)
        df['date'] = pd.to_datetime(df['date'])
        logging.info(f"OK Loaded {len(df)} rows")
        return df
    except Exception as e:
        logging.error(f"FAIL Loading: {e}")
        return None


def calculate_moving_averages(df):
    """Calculate moving averages per coin."""
    try:
        logging.info(f"→ Computing MA ({MA_WINDOWS} windows)...")
        
        for window in MA_WINDOWS:
            col_name = f'ma_{window}'
            df[col_name] = df.groupby('coin_id')['price'].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
        
        logging.info(f"OK MA computed")
        return df
    
    except Exception as e:
        logging.error(f"WARN MA: {e}")
        return df


def calculate_rsi(df, window=RSI_WINDOW):
    """Calculate RSI (Relative Strength Index) per coin."""
    try:
        logging.info(f"→ Computing RSI (window={window})...")
        
        def rsi(prices):
            deltas = np.diff(prices)
            seed = deltas[:window+1]
            up = seed[seed >= 0].sum() / window
            down = -seed[seed < 0].sum() / window
            
            rs = np.zeros_like(prices)
            rs[:window] = 100. - 100. / (1. + up / down) if down != 0 else 100.
            
            for i in range(window, len(prices)):
                delta = deltas[i - 1]
                if delta > 0:
                    upval = delta
                    downval = 0.
                else:
                    upval = 0.
                    downval = -delta
                
                up = (up * (window - 1) + upval) / window
                down = (down * (window - 1) + downval) / window
                
                rs[i] = 100. - 100. / (1. + up / down) if down != 0 else 100.
            
            return rs
        
        df['rsi'] = df.groupby('coin_id')['price'].transform(
            lambda x: rsi(x.values) if len(x) > window else np.nan
        )
        
        logging.info(f"OK RSI computed")
        return df
    
    except Exception as e:
        logging.error(f"WARN RSI: {e}")
        return df


def calculate_volatility(df, window=VOLATILITY_WINDOW):
    """Calculate rolling volatility."""
    try:
        logging.info(f"→ Computing volatility (window={window})...")
        
        df['volatility'] = df.groupby('coin_id')['price'].transform(
            lambda x: x.pct_change().rolling(window=window, min_periods=1).std() * 100
        )
        
        logging.info(f"OK Volatility computed")
        return df
    
    except Exception as e:
        logging.error(f"WARN Volatility: {e}")
        return df


def identify_trends(df):
    """Identify simple trend signals."""
    try:
        logging.info("→ Identifying trends...")
        
        # Trend: price above MA_30
        if 'price' in df.columns and 'ma_30' in df.columns:
            df['trend_bullish'] = (df['price'] > df['ma_30']).astype(int)
        
        # Overbought/oversold (RSI extremes)
        if 'rsi' in df.columns:
            df['signal_overbought'] = (df['rsi'] > 70).astype(int)
            df['signal_oversold'] = (df['rsi'] < 30).astype(int)
        
        logging.info("OK Trends identified")
        return df
    
    except Exception as e:
        logging.error(f"WARN Trends: {e}")
        return df


def save_featured_data(df):
    """Save featured data."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        df.to_csv(OUTPUT_FILE, index=False)
        logging.info(f"OK Saved: {OUTPUT_FILE}")
        logging.info(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
        return True
    
    except Exception as e:
        logging.error(f"FAIL Saving: {e}")
        return False


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("TRANSFORMATION - Script 2: Engineer Features")
    print("="*60 + "\n")
    
    try:
        df = load_data()
        if df is None or df.empty:
            logging.error("FAIL No data")
            return
        
        df = calculate_moving_averages(df)
        df = calculate_rsi(df)
        df = calculate_volatility(df)
        df = identify_trends(df)
        
        success = save_featured_data(df)
        
        if success:
            logging.info("\nOK Script 2 completed successfully\n")
        else:
            logging.error("\nFAIL Script 2 did not complete\n")
    
    except Exception as e:
        logging.error(f"\nFAIL Critical error: {e}\n")


if __name__ == "__main__":
    main()
