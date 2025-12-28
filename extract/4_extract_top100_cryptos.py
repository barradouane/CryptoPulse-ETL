"""
Extract top 100 cryptocurrencies metadata from CoinGecko API.
Retrieves comprehensive market data including price, volume, and market cap.
Output: data/master_top100_cryptos.csv
"""

import os
import requests
import pandas as pd
import logging
import math
from datetime import datetime
from pathlib import Path
import time

# Configuration
DATA_DIR = "data"
OUTPUT_FILE = f"{DATA_DIR}/master_top100_cryptos.csv"
COINGECKO_API = "https://api.coingecko.com/api/v3"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # Exponential backoff multiplier

# Create directory BEFORE logging config
Path(DATA_DIR).mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(f'{DATA_DIR}/extract_top100.log'),
        logging.StreamHandler()
    ]
)

def create_data_directory():
    """Create data directory (already done at module init)."""
    logging.info(f"OK Data directory ready: {DATA_DIR}")

def fetch_top_cryptos(limit=100):
    """Fetch top cryptocurrencies by market cap with comprehensive metadata."""
    all_cryptos = []
    pages_needed = math.ceil(limit / 250)  # Correct pagination calculation
    
    logging.info(f"-> Fetching top {limit} cryptocurrencies from CoinGecko...")
    logging.info(f"  Pages needed: {pages_needed}")
    
    for page in range(1, pages_needed + 1):
        retries = 0
        while retries < MAX_RETRIES:
            try:
                params = {
                    'vs_currency': 'usd',
                    'order': 'market_cap_desc',
                    'per_page': 250,
                    'page': page,
                    'sparkline': False,
                    'price_change_percentage': '1h,24h,7d,30d,1y'
                }
                
                response = requests.get(
                    f"{COINGECKO_API}/coins/markets",
                    params=params,
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    all_cryptos.extend(data)
                    logging.info(f"  OK Page {page}/{pages_needed}: {len(data)} cryptos fetched")
                    time.sleep(2)  # Rate limiting
                    break  # Success, exit retry loop
                
                elif response.status_code == 429:
                    # Rate limited: wait with exponential backoff
                    wait_time = RETRY_BACKOFF ** retries
                    logging.warning(f"  WARN Rate limited (429) on page {page}. Waiting {wait_time}s before retry {retries+1}/{MAX_RETRIES}...")
                    time.sleep(wait_time)
                    retries += 1
                
                else:
                    logging.error(f"  FAIL Error fetching page {page}: {response.status_code}")
                    break  # Don't retry on other errors
                    
            except Exception as e:
                if retries < MAX_RETRIES - 1:
                    wait_time = RETRY_BACKOFF ** retries
                    logging.warning(f"  WARN Exception on page {page}: {str(e)}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    retries += 1
                else:
                    logging.error(f"  FAIL Exception on page {page} (max retries): {str(e)}")
                    break
    
    return all_cryptos[:limit]

def enrich_crypto_data(cryptos):
    """
    Enrich crypto data with additional calculated fields.
    """
    enriched = []
    
    logging.info(f"-> Enriching data for {len(cryptos)} cryptocurrencies...")
    
    for crypto in cryptos:
        try:
            enriched_crypto = {
                # Identifiers
                'id': crypto.get('id'),
                'symbol': crypto.get('symbol', '').upper(),
                'name': crypto.get('name'),
                'rank': crypto.get('market_cap_rank', 999),
                
                # Price data
                'current_price': crypto.get('current_price', 0),
                'ath': crypto.get('ath', 0),
                'ath_date': crypto.get('ath_date', ''),
                'atl': crypto.get('atl', 0),
                'atl_date': crypto.get('atl_date', ''),
                
                # Market data
                'market_cap': crypto.get('market_cap', 0),
                'total_volume': crypto.get('total_volume', 0),
                'circulating_supply': crypto.get('circulating_supply', 0),
                'total_supply': crypto.get('total_supply', 0),
                'max_supply': crypto.get('max_supply', 0),
                
                # Price changes
                'price_change_1h': crypto.get('price_change_percentage_1h_in_currency', 0),
                'price_change_24h': crypto.get('price_change_percentage_24h', 0),
                'price_change_7d': crypto.get('price_change_percentage_7d_in_currency', 0),
                'price_change_30d': crypto.get('price_change_percentage_30d_in_currency', 0),
                'price_change_1y': crypto.get('price_change_percentage_1y_in_currency', 0),
                
                # Calculated metrics
                'distance_from_ath_pct': round(
                    ((crypto.get('current_price', 0) - crypto.get('ath', 1)) / crypto.get('ath', 1)) * 100, 2
                ) if crypto.get('ath', 0) > 0 else 0,
                
                'volume_to_mcap_ratio': round(
                    crypto.get('total_volume', 0) / crypto.get('market_cap', 1), 4
                ) if crypto.get('market_cap', 0) > 0 else 0,
                
                # Metadata
                'last_updated': crypto.get('last_updated', ''),
                'extracted_at': datetime.utcnow().isoformat()
            }
            
            enriched.append(enriched_crypto)
            
        except Exception as e:
            logging.warning(f"  WARN Error enriching {crypto.get('id', 'unknown')}: {str(e)}")
    
    logging.info(f"OK Enriched {len(enriched)} cryptocurrencies")
    return enriched

def save_to_csv(data, output_file):
    """Save enriched data to CSV."""
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    
    file_size = os.path.getsize(output_file) / 1024
    logging.info(f"OK Data saved: {output_file}")
    logging.info(f"  Rows: {len(df)} | Columns: {len(df.columns)} | Size: {file_size:.2f} KB")
    logging.info(f"  Top 5 cryptos: {', '.join(df['symbol'].head().tolist())}")

def main():
    """Main execution."""
    print("\n" + "="*60)
    print("EXTRACTION MASSIVE - Script 4: Top 100 Cryptos")
    print("="*60 + "\n")
    
    start_time = time.time()
    
    try:
        # Create directory
        create_data_directory()
        
        # Fetch top 100 cryptos
        cryptos = fetch_top_cryptos(limit=100)
        logging.info(f"OK Total cryptos fetched: {len(cryptos)}")
        
        if not cryptos:
            logging.error("FAIL No cryptocurrencies fetched. Exiting.")
            return
        
        # Enrich data
        enriched_data = enrich_crypto_data(cryptos)
        
        # Save to CSV
        save_to_csv(enriched_data, OUTPUT_FILE)
        
        duration = time.time() - start_time
        logging.info(f"\nOK Script 4 completed successfully in {duration:.2f}s")
        logging.info(f"-> Master list ready: {OUTPUT_FILE}")
        
    except Exception as e:
        logging.error(f"FAIL Script failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
