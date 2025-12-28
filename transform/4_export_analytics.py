"""
Generate analytics summaries and analysis-ready datasets.
Input: data/merged_crypto_dataset.csv
Outputs: daily_coin_summary.csv, portfolio_snapshot.csv, analysis_ready.csv
"""

import pandas as pd
import numpy as np
import logging
import json
from datetime import datetime
from pathlib import Path

# Configuration
DATA_DIR = "data"
INPUT_FILE = f"{DATA_DIR}/merged_crypto_dataset.csv"
OUTPUT_DAILY = f"{DATA_DIR}/daily_coin_summary.csv"
OUTPUT_PORTFOLIO = f"{DATA_DIR}/portfolio_snapshot.csv"
OUTPUT_ANALYSIS = f"{DATA_DIR}/analysis_ready.csv"
SUMMARY_JSON = f"{DATA_DIR}/dataset_summary.json"
LOG_FORMAT = "%(asctime)s - [%(levelname)s] - %(message)s"

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, datefmt='%Y-%m-%d %H:%M:%S')


def load_data():
    """Load merged dataset."""
    try:
        logging.info(f"→ Loading: {INPUT_FILE}")
        df = pd.read_csv(INPUT_FILE)
        df['date'] = pd.to_datetime(df['date'])
        logging.info(f"OK Loaded {len(df)} rows")
        return df
    except Exception as e:
        logging.error(f"FAIL Loading: {e}")
        return None


def generate_daily_summary(df):
    """Generate daily summary per coin."""
    try:
        logging.info("→ Generating daily coin summaries...")
        
        # Group by coin and date
        summary = df.groupby(['coin_id', 'date']).agg({
            'price': ['first', 'last', 'min', 'max'],
            'market_cap': 'mean',
            'total_volume': 'mean',
            'ma_7': 'last',
            'ma_30': 'last',
            'rsi': 'last',
            'volatility': 'last',
            'trend_bullish': 'last',
            'headline_count': 'first'
        }).reset_index()
        
        # Flatten column names
        summary.columns = ['coin_id', 'date', 'price_open', 'price_close', 'price_low', 'price_high',
                          'market_cap', 'volume', 'ma_7', 'ma_30', 'rsi', 'volatility', 'trend_bullish', 'headlines']
        
        logging.info(f"OK Generated {len(summary)} daily records")
        return summary
    
    except Exception as e:
        logging.error(f"WARN Daily summary: {e}")
        return None


def generate_portfolio_snapshot(df):
    """Generate latest portfolio snapshot (most recent date)."""
    try:
        logging.info("→ Generating portfolio snapshot...")
        
        # Get latest date per coin
        latest = df.loc[df.groupby('coin_id')['date'].idxmax()]
        
        # Select key columns
        snapshot_cols = ['coin_id', 'date', 'price', 'market_cap', 'trend_bullish', 'rsi', 'volatility', 'headline_count']
        snapshot = latest[[c for c in snapshot_cols if c in latest.columns]]
        
        logging.info(f"OK Generated snapshot for {len(snapshot)} coins")
        return snapshot
    
    except Exception as e:
        logging.error(f"WARN Portfolio snapshot: {e}")
        return None


def prepare_analysis_ready(df):
    """Prepare data ready for ML/analysis (dropna, standardize)."""
    try:
        logging.info("→ Preparing analysis-ready dataset...")
        
        # Select analysis columns
        analysis_cols = ['coin_id', 'date', 'price', 'price_change_1d', 'price_pct_change_1d',
                        'ma_7', 'ma_30', 'rsi', 'volatility', 'trend_bullish', 'market_cap']
        available_cols = [c for c in analysis_cols if c in df.columns]
        analysis_df = df[available_cols].copy()
        
        # Drop rows with NaN in critical columns
        critical = ['price', 'date']
        analysis_df = analysis_df.dropna(subset=[c for c in critical if c in analysis_df.columns])
        
        logging.info(f"OK Prepared {len(analysis_df)} rows for analysis")
        return analysis_df
    
    except Exception as e:
        logging.error(f"WARN Analysis prep: {e}")
        return None


def generate_summary_stats(df):
    """Generate summary statistics."""
    try:
        logging.info("→ Computing summary statistics...")
        
        stats = {
            'total_records': len(df),
            'unique_coins': df['coin_id'].nunique() if 'coin_id' in df.columns else 0,
            'date_range': {
                'start': df['date'].min().isoformat() if 'date' in df.columns else None,
                'end': df['date'].max().isoformat() if 'date' in df.columns else None
            },
            'price_stats': {
                'min': float(df['price'].min()) if 'price' in df.columns else None,
                'max': float(df['price'].max()) if 'price' in df.columns else None,
                'mean': float(df['price'].mean()) if 'price' in df.columns else None
            },
            'rsi_distribution': {
                'overbought_count': int((df['rsi'] > 70).sum()) if 'rsi' in df.columns else 0,
                'oversold_count': int((df['rsi'] < 30).sum()) if 'rsi' in df.columns else 0
            },
            'generated_at': datetime.now().isoformat()
        }
        
        logging.info(f"OK Stats computed")
        return stats
    
    except Exception as e:
        logging.error(f"WARN Stats: {e}")
        return {}


def save_outputs(daily_df, portfolio_df, analysis_df, stats):
    """Save all output files."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        
        success_count = 0
        
        if daily_df is not None:
            daily_df.to_csv(OUTPUT_DAILY, index=False)
            logging.info(f"OK Saved: {OUTPUT_DAILY}")
            success_count += 1
        
        if portfolio_df is not None:
            portfolio_df.to_csv(OUTPUT_PORTFOLIO, index=False)
            logging.info(f"OK Saved: {OUTPUT_PORTFOLIO}")
            success_count += 1
        
        if analysis_df is not None:
            analysis_df.to_csv(OUTPUT_ANALYSIS, index=False)
            logging.info(f"OK Saved: {OUTPUT_ANALYSIS}")
            success_count += 1
        
        if stats:
            with open(SUMMARY_JSON, 'w') as f:
                json.dump(stats, f, indent=2)
            logging.info(f"OK Saved: {SUMMARY_JSON}")
            success_count += 1
        
        return success_count == 4
    
    except Exception as e:
        logging.error(f"FAIL Saving: {e}")
        return False


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("TRANSFORMATION - Script 4: Export Analytics")
    print("="*60 + "\n")
    
    try:
        df = load_data()
        if df is None or df.empty:
            logging.error("FAIL No data")
            return
        
        daily_df = generate_daily_summary(df)
        portfolio_df = generate_portfolio_snapshot(df)
        analysis_df = prepare_analysis_ready(df)
        stats = generate_summary_stats(df)
        
        success = save_outputs(daily_df, portfolio_df, analysis_df, stats)
        
        if success:
            logging.info("\nOK Script 4 completed successfully\n")
        else:
            logging.error("\nFAIL Script 4 did not complete fully\n")
    
    except Exception as e:
        logging.error(f"\nFAIL Critical error: {e}\n")


if __name__ == "__main__":
    main()
