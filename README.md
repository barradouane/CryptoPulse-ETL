# CryptoPulse ETL

Minimal ETL to extract:
- Kaggle reference (`1_extract_kaggle.py`)
- Cryptonews headlines (`3_extract_scraping.py`)
- CoinGecko top 100 (`4_extract_top100_cryptos.py`)
- 2025 history for 12 core coins (`5_extract_2025_historical.py`)

Quick start:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\.venv\Scripts\python.exe 1_extract_kaggle.py
.\.venv\Scripts\python.exe 3_extract_scraping.py
.\.venv\Scripts\python.exe 4_extract_top100_cryptos.py
.\.venv\Scripts\python.exe 5_extract_2025_historical.py
```
