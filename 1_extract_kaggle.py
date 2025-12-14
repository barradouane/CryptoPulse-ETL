"""
EXTRACTION LAYER - Script 1: Kaggle Dataset
Downloads cryptocurrency history from Kaggle and creates reference file with ATH (All Time High).
"""

import os
import json
import csv
import pandas as pd
from datetime import datetime
from pathlib import Path
import logging
import zipfile

# Setup Kaggle authentication BEFORE importing kaggle
kaggle_json_path = os.path.expanduser('~/.kaggle/kaggle.json')
if os.path.exists(kaggle_json_path):
    try:
        with open(kaggle_json_path, 'r') as f:
            credentials = json.load(f)
        os.environ['KAGGLE_USERNAME'] = credentials.get('username', '')
        os.environ['KAGGLE_KEY'] = credentials.get('key', '')
    except Exception as e:
        logging.warning(f"Could not load Kaggle credentials: {e}")

# Configuration
DATA_DIR = "data"
EXTRACT_DIR = os.path.join(DATA_DIR, "kaggle_extract")
KAGGLE_DATASET = "sudalairajkumar/cryptocurrencypricehistory"
OUTPUT_REF = f"{DATA_DIR}/ref_crypto_ath.csv"
MAX_CRYPTOS = 100
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# Setup logging with timestamps
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)


def create_data_directories():
    """Create data directories if they don't exist."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        Path(EXTRACT_DIR).mkdir(exist_ok=True)
        logging.info(f"✓ Data directories created: {DATA_DIR}, {EXTRACT_DIR}")
    except Exception as e:
        logging.error(f"✗ Error creating directories: {str(e)}")
        raise


def download_kaggle_dataset():
    """Download and extract Kaggle dataset using API token."""
    try:
        logging.info(f"→ Attempting to download dataset: {KAGGLE_DATASET}")
        
        import json
        from kaggle.api.kaggle_api_extended import KaggleApi
        
        # Load credentials from kaggle.json
        kaggle_json_path = os.path.expanduser('~/.kaggle/kaggle.json')
        if not os.path.exists(kaggle_json_path):
            logging.error(f"✗ Kaggle credentials not found at {kaggle_json_path}")
            return False
        
        # Read and set credentials
        with open(kaggle_json_path, 'r') as f:
            credentials = json.load(f)
        
        os.environ['KAGGLE_USERNAME'] = credentials.get('username')
        os.environ['KAGGLE_KEY'] = credentials.get('key')
        
        api = KaggleApi()
        api.authenticate()
        logging.info("✓ Kaggle API authenticated successfully")
        
        # Download dataset
        logging.info(f"→ Downloading {KAGGLE_DATASET}...")
        api.dataset_download_files(KAGGLE_DATASET, path=EXTRACT_DIR, unzip=True)
        logging.info("✓ Dataset downloaded and extracted")
        
        return True
    
    except Exception as e:
        logging.error(f"✗ Kaggle download failed: {str(e)}")
        return False


def process_crypto_files():
    """
    Process crypto CSV files from Kaggle dataset.
    Extract ATH (All Time High) and latest market cap.
    """
    crypto_data = []
    
    try:
        logging.info(f"→ Processing CSV files from {EXTRACT_DIR}...")
        
        csv_files = list(Path(EXTRACT_DIR).glob("*.csv"))
        logging.info(f"  Found {len(csv_files)} CSV files")
        
        for csv_file in csv_files:
            try:
                # Extract coin name from filename (e.g., coin_Bitcoin.csv -> bitcoin)
                parts = csv_file.stem.split('_')
                coin_id = parts[1].lower() if len(parts) > 1 else parts[0].lower()
                
                # Read CSV
                df = pd.read_csv(csv_file, parse_dates=['Date'])
                
                if df.empty or 'High' not in df.columns:
                    logging.warning(f"  ⚠ Skipping {csv_file.name}: missing required columns")
                    continue
                
                # Calculate ATH (All Time High)
                ath = df['High'].max()
                
                # Get latest market cap (last row sorted by date)
                df_sorted = df.sort_values('Date', ascending=False)
                market_cap = 0
                if 'Market Cap' in df_sorted.columns:
                    market_cap = df_sorted.iloc[0]['Market Cap']
                
                crypto_data.append({
                    'id': coin_id,
                    'symbol': coin_id.upper(),
                    'ath': round(ath, 2),
                    'market_cap': market_cap
                })
                
                logging.info(f"  ✓ {coin_id.upper()}: ATH=${ath:,.2f}")
            
            except Exception as e:
                logging.warning(f"  ⚠ Error processing {csv_file.name}: {str(e)}")
                continue
        
        logging.info(f"✓ Processed {len(crypto_data)} cryptocurrencies")
        return crypto_data
    
    except Exception as e:
        logging.error(f"✗ Error processing files: {str(e)}")
        return []


def consolidate_and_save(crypto_data):
    """
    Consolidate data, sort by market cap, keep top 100.
    Save to CSV.
    """
    if not crypto_data:
        logging.warning("⚠ No crypto data to save")
        return False
    
    try:
        # Convert to DataFrame
        df = pd.DataFrame(crypto_data)
        
        # Sort by market cap descending
        df = df.sort_values('market_cap', ascending=False, na_position='last')
        
        # Keep top MAX_CRYPTOS
        df = df.head(MAX_CRYPTOS).reset_index(drop=True)
        
        # Save to CSV
        df.to_csv(OUTPUT_REF, index=False)
        logging.info(f"✓ Saved {len(df)} cryptos to {OUTPUT_REF}")
        logging.info(f"  Columns: id, symbol, ath, market_cap")
        
        return True
    
    except Exception as e:
        logging.error(f"✗ Error saving data: {str(e)}")
        return False


def generate_default_reference():
    """Generate default reference file if Kaggle download fails."""
    try:
        logging.info("→ Generating default crypto reference...")
        
        default_cryptos = [
            {'id': 'bitcoin', 'symbol': 'BTC', 'ath': 69045.00, 'market_cap': 1200000000000},
            {'id': 'ethereum', 'symbol': 'ETH', 'ath': 4891.70, 'market_cap': 250000000000},
            {'id': 'binancecoin', 'symbol': 'BNB', 'ath': 686.31, 'market_cap': 100000000000},
            {'id': 'solana', 'symbol': 'SOL', 'ath': 259.96, 'market_cap': 80000000000},
            {'id': 'ripple', 'symbol': 'XRP', 'ath': 3.84, 'market_cap': 50000000000},
            {'id': 'cardano', 'symbol': 'ADA', 'ath': 3.10, 'market_cap': 30000000000},
            {'id': 'dogecoin', 'symbol': 'DOGE', 'ath': 0.74, 'market_cap': 20000000000},
            {'id': 'avalanche-2', 'symbol': 'AVAX', 'ath': 146.22, 'market_cap': 15000000000},
            {'id': 'chainlink', 'symbol': 'LINK', 'ath': 52.88, 'market_cap': 12000000000},
            {'id': 'polygon', 'symbol': 'MATIC', 'ath': 2.92, 'market_cap': 10000000000},
        ]
        
        df = pd.DataFrame(default_cryptos)
        df.to_csv(OUTPUT_REF, index=False)
        logging.info(f"✓ Default reference saved: {OUTPUT_REF} ({len(df)} cryptos)")
        
        return True
    
    except Exception as e:
        logging.error(f"✗ Error creating default reference: {str(e)}")
        return False


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("EXTRACTION - Script 1: Kaggle Dataset (ATH Reference)")
    print("="*60 + "\n")
    
    try:
        create_data_directories()
        
        # Try to download from Kaggle
        success = download_kaggle_dataset()
        
        if success:
            # Process downloaded files
            crypto_data = process_crypto_files()
            if crypto_data:
                consolidate_and_save(crypto_data)
            else:
                logging.warning("⚠ No crypto data processed, using defaults")
                generate_default_reference()
        else:
            # Fallback to default reference
            logging.warning("⚠ Kaggle download failed, generating default reference...")
            generate_default_reference()
        
        logging.info("\n✓ Script completed successfully")
        logging.info(f"→ Reference file ready: {OUTPUT_REF}\n")
    
    except Exception as e:
        logging.error(f"\n✗ Critical error: {str(e)}\n")
        generate_default_reference()


if __name__ == "__main__":
    main()
