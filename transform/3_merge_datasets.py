"""
Merge historical data, metadata, and news headlines into unified dataset.
Inputs: featured_historical_2025.csv, master_top100_cryptos.csv, raw_news_headlines.csv
Output: data/merged_crypto_dataset.csv
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path

# Configuration
DATA_DIR = "data"
HISTORICAL_FILE = f"{DATA_DIR}/featured_historical_2025.csv"
METADATA_FILE = f"{DATA_DIR}/master_top100_cryptos.csv"
HEADLINES_FILE = f"{DATA_DIR}/raw_news_headlines.csv"
OUTPUT_FILE = f"{DATA_DIR}/merged_crypto_dataset.csv"
LOG_FORMAT = "%(asctime)s - [%(levelname)s] - %(message)s"

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, datefmt='%Y-%m-%d %H:%M:%S')


def load_data():
    """Load all required datasets."""
    try:
        logging.info("→ Loading datasets...")
        
        if not Path(HISTORICAL_FILE).exists():
            logging.error(f"FAIL {HISTORICAL_FILE} not found")
            return None, None, None
        hist_df = pd.read_csv(HISTORICAL_FILE)
        hist_df['date'] = pd.to_datetime(hist_df['date'])
        logging.info(f"  OK Historical: {len(hist_df)} rows")
        
        # Metadata
        if not Path(METADATA_FILE).exists():
            logging.warning(f"WARN {METADATA_FILE} not found, will skip metadata merge")
            meta_df = None
        else:
            meta_df = pd.read_csv(METADATA_FILE)
            logging.info(f"  OK Metadata: {len(meta_df)} rows")
        
        # Headlines
        if not Path(HEADLINES_FILE).exists():
            logging.warning(f"WARN {HEADLINES_FILE} not found, will skip sentiment")
            head_df = None
        else:
            head_df = pd.read_csv(HEADLINES_FILE)
            logging.info(f"  OK Headlines: {len(head_df)} rows")
        
        return hist_df, meta_df, head_df
    
    except Exception as e:
        logging.error(f"FAIL Loading: {e}")
        return None, None, None


def merge_metadata(hist_df, meta_df):
    """Merge historical data with metadata."""
    try:
        logging.info("→ Merging historical + metadata...")
        
        if meta_df is None:
            logging.warning("WARN Metadata not available, skipping merge")
            return hist_df
        
        # Select key metadata columns
        meta_cols = ['id', 'symbol', 'rank', 'current_price', 'market_cap', 'price_change_1y']
        available_cols = [c for c in meta_cols if c in meta_df.columns]
        meta_subset = meta_df[['id'] + available_cols[1:] if 'id' in available_cols else available_cols]
        
        # Merge on coin_id = id
        merged = hist_df.merge(
            meta_subset,
            left_on='coin_id',
            right_on='id',
            how='left'
        )
        
        logging.info(f"OK Merged: {len(merged)} rows")
        return merged
    
    except Exception as e:
        logging.error(f"WARN Metadata merge: {e}")
        return hist_df


def add_sentiment_aggregate(df, head_df):
    """Add aggregated sentiment from headlines."""
    try:
        logging.info("→ Adding sentiment aggregates...")
        
        if head_df is None:
            logging.warning("WARN Headlines not available, skipping sentiment")
            return df
        
        # Group headlines by coin_id, count articles
        headline_counts = head_df.groupby('coin_id').size().reset_index(name='headline_count')
        
        # Merge with main dataframe
        df = df.merge(headline_counts, on='coin_id', how='left')
        df['headline_count'] = df['headline_count'].fillna(0).astype(int)
        
        logging.info(f"OK Sentiment added")
        return df
    
    except Exception as e:
        logging.error(f"WARN Sentiment: {e}")
        return df


def clean_and_finalize(df):
    """Final cleanup and validation."""
    try:
        logging.info("→ Finalizing merged dataset...")
        
        # Sort by coin and date
        if 'coin_id' in df.columns and 'date' in df.columns:
            df = df.sort_values(['coin_id', 'date']).reset_index(drop=True)
        
        # Fill NaN in numeric columns with 0
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        
        logging.info(f"OK Finalized: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    except Exception as e:
        logging.error(f"WARN Finalization: {e}")
        return df


def save_merged_data(df):
    """Save merged dataset."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        df.to_csv(OUTPUT_FILE, index=False)
        logging.info(f"OK Saved: {OUTPUT_FILE}")
        logging.info(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
        logging.info(f"  Coins: {df['coin_id'].nunique() if 'coin_id' in df.columns else 'N/A'}")
        return True
    
    except Exception as e:
        logging.error(f"FAIL Saving: {e}")
        return False


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("TRANSFORMATION - Script 3: Merge Datasets")
    print("="*60 + "\n")
    
    try:
        hist_df, meta_df, head_df = load_data()
        if hist_df is None:
            logging.error("FAIL No historical data")
            return
        
        df = merge_metadata(hist_df, meta_df)
        df = add_sentiment_aggregate(df, head_df)
        df = clean_and_finalize(df)
        
        success = save_merged_data(df)
        
        if success:
            logging.info("\nOK Script 3 completed successfully\n")
        else:
            logging.error("\nFAIL Script 3 did not complete\n")
    
    except Exception as e:
        logging.error(f"\nFAIL Critical error: {e}\n")


if __name__ == "__main__":
    main()
