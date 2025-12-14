"""
EXTRACTION LAYER - Script 3: Web Scraping (Unstructured Data - Sentiment)
Scrapes crypto news headlines from cryptonews.com for sentiment analysis.
Output: data/raw_news_headlines.csv (per-coin short-term headlines)
"""

import csv
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime, timedelta, timezone
import urllib.parse
import logging
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Configuration
DATA_DIR = "data"
OUTPUT_NEWS = f"{DATA_DIR}/raw_news_headlines.csv"
TARGET_URL = "https://cryptonews.com/"
# Focus coins (12)
CORE_COINS = [
    "bitcoin", "ethereum", "binancecoin", "solana", "ripple", "cardano",
    "avalanche-2", "dogecoin", "polkadot", "polygon", "litecoin", "chainlink"
]
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}
TIMEOUT = 15


def create_data_directory():
    """Create data directory if it doesn't exist."""
    try:
        Path(DATA_DIR).mkdir(exist_ok=True)
        logging.info(f"✓ Data directory ready: {DATA_DIR}")
    except Exception as e:
        logging.error(f"✗ Error creating directory: {str(e)}")
        raise


def fetch_page():
    """Fetch and parse homepage."""
    try:
        logging.info(f"→ Fetching page: {TARGET_URL}")
        
        response = requests.get(TARGET_URL, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        
        logging.info(f"✓ Page fetched successfully ({len(response.content)} bytes)")
        return BeautifulSoup(response.content, 'html.parser')
    
    except requests.exceptions.Timeout:
        logging.error(f"✗ Request timeout after {TIMEOUT}s")
        return None
    
    except requests.exceptions.RequestException as e:
        logging.error(f"✗ Request failed: {str(e)}")
        return None
    
    except Exception as e:
        logging.error(f"✗ Error fetching page: {str(e)}")
        return None


def extract_headlines(soup):
    """
    Extract generic homepage headlines.
    """
    headlines = []
    
    try:
        logging.info("→ Extracting headlines from page...")
        
        # Strategy 1: Try article tags with headline classes
        headline_selectors = [
            soup.find_all('a', class_=lambda x: x and 'title' in x.lower()),
            soup.find_all('a', class_=lambda x: x and 'headline' in x.lower()),
            soup.find_all('a', class_=lambda x: x and 'article' in x.lower()),
            soup.find_all('h4'),
            soup.find_all('h3'),
            soup.find_all('a', limit=50)  # Fallback: first 50 links
        ]
        
        article_elements = []
        for selector in headline_selectors:
            if selector:
                article_elements.extend(selector)
            if len(article_elements) > 0:
                break  # Use first successful selector
        
        logging.info(f"→ Found {len(article_elements)} potential headline elements")
        
        seen_headlines = set()  # Avoid duplicates
        
        for element in article_elements:
            try:
                # Extract text
                headline_text = element.get_text(strip=True)
                
                # Clean up
                headline_text = ' '.join(headline_text.split())  # Remove extra whitespace
                
                # Filter: minimum length and not already seen
                if (headline_text and 
                    len(headline_text) > 10 and 
                    headline_text not in seen_headlines):
                    
                    # Extract link
                    link = element.get('href', '')
                    
                    # Make absolute URL if relative
                    if link.startswith('/'):
                        link = TARGET_URL.rstrip('/') + link
                    elif not link.startswith('http'):
                        link = TARGET_URL.rstrip('/') + '/' + link
                    
                    headlines.append({
                        'title': headline_text[:500],
                        'source': 'cryptonews.com',
                        'coin_id': 'general',
                        'link': link,
                        'extracted_at': datetime.now(timezone.utc).isoformat()
                    })
                    
                    seen_headlines.add(headline_text)
                    logging.debug(f"  Extracted: {headline_text[:80]}...")
            
            except Exception as e:
                logging.debug(f"  Error processing element: {str(e)}")
                continue
        
        logging.info(f"✓ Extracted {len(headlines)} unique headlines")
        return headlines
    
    except Exception as e:
        logging.error(f"✗ Error extracting headlines: {str(e)}")
        return []


def save_headlines(headlines):
    """Save headlines to CSV file."""
    try:
        if not headlines:
            logging.warning("⚠ No headlines to save")
            return False
        
        with open(OUTPUT_NEWS, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['title', 'source', 'coin_id', 'link', 'extracted_at'])
            writer.writeheader()
            writer.writerows(headlines)
        
        logging.info(f"✓ Headlines saved: {OUTPUT_NEWS}")
        logging.info(f"  Rows: {len(headlines)}")
        return True
    
    except Exception as e:
        logging.error(f"✗ Error saving headlines: {str(e)}")
        return False

def fetch_coin_short_headlines(coin_id):
    """Fetch short-term headlines per coin using site search query."""
    try:
        query = urllib.parse.quote(coin_id.replace('-', ' '))
        search_url = f"https://cryptonews.com/search/?q={query}"
        logging.info(f"-> Fetching coin headlines: {coin_id} -> {search_url}")
        resp = requests.get(search_url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, 'html.parser')
        items = soup.find_all('a', class_=lambda x: x and ('title' in x.lower() or 'headline' in x.lower()))
        results = []
        seen = set()
        for a in items[:20]:
            title = a.get_text(strip=True)
            if not title or len(title) < 8 or title in seen:
                continue
            link = a.get('href', '')
            if link.startswith('/'):
                link = TARGET_URL.rstrip('/') + link
            elif not link.startswith('http'):
                link = TARGET_URL.rstrip('/') + '/' + link
            results.append({
                'title': title[:300],
                'source': 'cryptonews.com',
                'coin_id': coin_id,
                'link': link,
                'extracted_at': datetime.now(timezone.utc).isoformat()
            })
            seen.add(title)
        logging.info(f"OK {coin_id}: {len(results)} headlines")
        return results
    except Exception as e:
        logging.warning(f"WARN {coin_id} search failed: {e}")
        return []

def collect_short_term_for_core():
    """Collect short-term per-coin headlines for the 12 core coins."""
    all_rows = []
    for cid in CORE_COINS:
        rows = fetch_coin_short_headlines(cid)
        all_rows.extend(rows)
        time.sleep(1.0)
    return all_rows


def main():
    """Main execution pipeline."""
    print("\n" + "="*60)
    print("EXTRACTION LAYER - Script 3: Web Scraping (Sentiment Data)")
    print("="*60)
    logging.info("Starting Script 3: Web scraping extraction pipeline")
    
    try:
        # Step 1: Create directory
        create_data_directory()
        
        # Step 2: Fetch homepage headlines (general)
        soup = fetch_page()
        if soup is None:
            logging.error("✗ Could not fetch page")
            print()
            return
        
        # Step 3: Extract general headlines
        general_headlines = extract_headlines(soup)
        # Step 3b: Per-coin short-term headlines
        coin_headlines = collect_short_term_for_core()
        headlines = (general_headlines or []) + (coin_headlines or [])
        
        if not headlines:
            logging.warning("⚠ No headlines extracted")
            print()
            return
        
        # Step 4: Save headlines
        success = save_headlines(headlines)
        
        if success:
            logging.info("\n✓ Script 3 completed successfully")
            logging.info(f"→ Headlines file ready: {OUTPUT_NEWS}")
        else:
            logging.error("✗ Script 3 failed to save headlines")
        
        print()
    
    except Exception as e:
        logging.error(f"✗ Critical error in Script 3: {str(e)}")


if __name__ == "__main__":
    main()
