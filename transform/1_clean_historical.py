"""
Clean and normalize historical cryptocurrency price data.
Input: data/historical_2025/all_cryptos_2025_historical.csv
Output: data/cleaned_historical_2025.csv
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
from pathlib import Path

# Configuration
DATA_DIR = "data"
INPUT_FILE = f"{DATA_DIR}/historical_2025/all_cryptos_2025_historical.csv"
OUTPUT_FILE = f"{DATA_DIR}/cleaned_historical_2025.csv"
LOG_FORMAT = "%(asctime)s - [%(levelname)s] - %(message)s"

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, datefmt='%Y-%m-%d %H:%M:%S')


def load_data():
    """Load raw historical data."""
    try:
        logging.info(f"→ Loading: {INPUT_FILE}")
        df = pd.read_csv(INPUT_FILE)
        logging.info(f"OK Loaded {len(df)} rows, {len(df.columns)} columns")
        logging.info(f"  Columns: {', '.join(df.columns.tolist())}")
        return df
    except Exception as e:
        logging.error(f"FAIL Loading data: {e}")
        return None


def clean_data(df):
    """Clean and normalize data."""
    try:
        logging.info("→ Cleaning data...")
        
        # Parse date column
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Handle missing coin_id (fill with 'unknown' or drop)
        if 'coin_id' in df.columns:
            df['coin_id'] = df['coin_id'].fillna('unknown')
        
        # Remove rows with critical null values
        critical_cols = ['date', 'price']
        initial_rows = len(df)
        df = df.dropna(subset=critical_cols)
        dropped = initial_rows - len(df)
        if dropped > 0:
            logging.info(f"  Dropped {dropped} rows with null critical values")
        
        # Ensure numeric types
        numeric_cols = ['price', 'market_cap', 'total_volume']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove outliers (price < 0 or extreme values)
        df = df[(df['price'] >= 0) if 'price' in df.columns else True]
        
        # Sort by coin and date
        if 'coin_id' in df.columns and 'date' in df.columns:
            df = df.sort_values(['coin_id', 'date']).reset_index(drop=True)
        
        logging.info(f"OK Cleaned {len(df)} rows remain")
        return df
    
    except Exception as e:
        logging.error(f"FAIL Cleaning: {e}")
        return None


def add_derived_fields(df):
    """Add derived fields like price change, volume ratio."""
    try:
        logging.info("→ Adding derived fields...")
        
        # Price changes
        if 'price' in df.columns:
            df['price_change_1d'] = df.groupby('coin_id')['price'].diff()
            df['price_pct_change_1d'] = df.groupby('coin_id')['price'].pct_change() * 100
        
        # Volume to market cap ratio
        if 'total_volume' in df.columns and 'market_cap' in df.columns:
            df['volume_market_cap_ratio'] = (df['total_volume'] / df['market_cap']).replace([np.inf, -np.inf], np.nan)
        
        logging.info("OK Derived fields added")
        return df
    
    except Exception as e:
        logging.error(f"WARN Adding fields: {e}")
        return df


def validate_data(df):
    """Validate data integrity."""
    try:
        logging.info("→ Validating data...")
        
        # Check for duplicates
        if 'coin_id' in df.columns and 'date' in df.columns:
            dupes = df.duplicated(subset=['coin_id', 'date']).sum()
            if dupes > 0:
                logging.warning(f"  Found {dupes} duplicate rows (coin_id, date)")
                df = df.drop_duplicates(subset=['coin_id', 'date'])
        
        # Date range check
        if 'date' in df.columns:
            min_date = df['date'].min()
            max_date = df['date'].max()
            logging.info(f"  Date range: {min_date.date()} to {max_date.date()}")
        
        # Null summary
        nulls = df.isnull().sum()
        if nulls.sum() > 0:
            logging.info(f"  Null values: {nulls[nulls > 0].to_dict()}")
        
        logging.info(f"OK Validation complete")
        return df
    
    except Exception as e:
        logging.error(f"WARN Validation: {e}")
        return df


def save_cleaned_data(df):
    """Save cleaned data to CSV."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        df.to_csv(OUTPUT_FILE, index=False)
        logging.info(f"OK Saved cleaned data: {OUTPUT_FILE}")
        logging.info(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
        return True
    
    except Exception as e:
        logging.error(f"FAIL Saving: {e}")
        return False


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("TRANSFORMATION - Script 1: Clean Historical Data")
    print("="*60 + "\n")
    
    try:
        # Load
        df = load_data()
        if df is None or df.empty:
            logging.error("FAIL No data to process")
            return
        
        # Clean
        df = clean_data(df)
        if df is None:
            return
        
        # Add derived fields
        df = add_derived_fields(df)
        
        # Validate
        df = validate_data(df)
        
        # Save
        success = save_cleaned_data(df)
        
        if success:
            logging.info("\nOK Script 1 completed successfully\n")
        else:
            logging.error("\nFAIL Script 1 did not complete\n")
    
    except Exception as e:
        logging.error(f"\nFAIL Critical error: {e}\n")


if __name__ == "__main__":
    main()
