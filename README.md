# CryptoPulse ETL

**Python · Market data · Web scraping**

CryptoPulse collects four complementary datasets for comparing historical prices, market rankings and news coverage. Each source has its own extraction script so a single dataset can be refreshed independently.

| Research question | Source and implementation |
| --- | --- |
| What was each asset’s historical high in the reference data? | [Kaggle price history](1_extract_kaggle.py) |
| Which stories appeared in the news feed? | [Cryptonews headlines](3_extract_scraping.py) |
| Which assets ranked in the top 100 at extraction time? | [CoinGecko snapshot](4_extract_top100_cryptos.py) |
| How did 12 selected assets move through 2025? | [Historical series](5_extract_2025_historical.py) |

## Working with the data

Use the snapshot date when comparing rankings. The top 100 reflects the time of collection, while the historical series follows a fixed selection of assets. See the [data directory](data/README.md) for the output layout.

## Credentials

The Kaggle extractor reads `~/.kaggle/kaggle.json`, sets `KAGGLE_USERNAME` and `KAGGLE_KEY` in the process environment and calls `KaggleApi.authenticate()` before downloading the archive. Keep the file outside the repository. The other scripts run independently of this credential.

## Run locally with PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\.venv\Scripts\python.exe 1_extract_kaggle.py
.\.venv\Scripts\python.exe 3_extract_scraping.py
.\.venv\Scripts\python.exe 4_extract_top100_cryptos.py
.\.venv\Scripts\python.exe 5_extract_2025_historical.py
```
