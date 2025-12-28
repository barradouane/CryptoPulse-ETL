# How the Airflow Pipeline Works

## Overview
Your crypto ETL pipeline is now containerized with Apache Airflow orchestration. Here's how it works:

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AIRFLOW SCHEDULER                        │
│            (Triggers DAGs on schedule: 2 AM daily)           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    AIRFLOW WEBSERVER                         │
│         (UI at http://localhost:8080 - Monitor & Control)   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              crypto_etl_pipeline DAG                         │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────┐          │
│  │  EXTRACT PHASE (Parallel)                     │          │
│  │  ├─ extract_kaggle                            │          │
│  │  ├─ extract_top100                            │          │
│  │  ├─ extract_historical                        │          │
│  │  └─ extract_news                              │          │
│  └───────────────────────────────────────────────┘          │
│                       │                                      │
│                       ▼                                      │
│  ┌───────────────────────────────────────────────┐          │
│  │  TRANSFORM PHASE (Sequential)                 │          │
│  │  1. clean_data                                │          │
│  │  2. engineer_features                         │          │
│  │  3. merge_datasets                            │          │
│  │  4. export_analytics                          │          │
│  └───────────────────────────────────────────────┘          │
│                       │                                      │
│                       ▼                                      │
│  ┌───────────────────────────────────────────────┐          │
│  │  LOAD PHASE                                   │          │
│  │  1. data_quality_check                        │          │
│  │  2. load_snowflake                            │          │
│  └───────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              SNOWFLAKE DATA WAREHOUSE                        │
│          CRYPTO_DB.PUBLIC.CRYPTO_DATA                        │
│              (7,634+ rows of crypto data)                    │
└─────────────────────────────────────────────────────────────┘
```

## How to Use

### 1. Access Airflow UI
```
http://localhost:8080
```
- **Username:** airflow
- **Password:** airflow

### 2. Find Your DAG
In the Airflow UI:
- Look for **crypto_etl_pipeline** in the DAG list
- You'll see:
  - Schedule: Daily at 02:00 UTC
  - Last Run: (timestamp)
  - Next Run: (timestamp)
  - Status: Running/Success/Failed

### 3. Manual Trigger (Test Run)
To run the pipeline immediately:
1. Click on the **crypto_etl_pipeline** DAG name
2. Click the ▶️ **Play** button (top right)
3. Select **Trigger DAG**
4. Watch tasks execute in real-time

### 4. Monitor Execution

#### Task Colors:
- 🟢 **Green (success)**: Task completed successfully
- 🟡 **Yellow (running)**: Task currently executing
- 🔴 **Red (failed)**: Task failed - click to see error logs
- ⚪ **Gray (pending)**: Waiting for dependencies

#### Task Flow:
```
┌──────────────────────────────────────────┐
│  Extract (4 tasks run in parallel)       │
│  Takes ~2-3 minutes                      │
│  - Downloads Kaggle data                 │
│  - Fetches top 100 cryptos               │
│  - Gets 2025 historical OHLCV            │
│  - Scrapes news headlines                │
└──────────────────────────────────────────┘
                  ▼
┌──────────────────────────────────────────┐
│  Transform (4 tasks run sequentially)    │
│  Takes ~1-2 minutes                      │
│  - Cleans historical data                │
│  - Engineers features (MA, RSI, etc.)    │
│  - Merges all datasets                   │
│  - Exports analytics                     │
└──────────────────────────────────────────┘
                  ▼
┌──────────────────────────────────────────┐
│  Load (2 tasks run sequentially)         │
│  Takes ~30-60 seconds                    │
│  - Quality check (validates data)        │
│  - Load to Snowflake via SnowSQL        │
└──────────────────────────────────────────┘
```

### 5. View Task Logs
1. Click on any task box in the Graph View
2. Click **Log** button
3. See real-time execution output
4. Check for errors or warnings

### 6. Check Snowflake Data
After successful run, verify in Snowflake:
```sql
SELECT COUNT(*) FROM CRYPTO_DB.PUBLIC.CRYPTO_DATA;
SELECT DISTINCT crypto_id FROM CRYPTO_DB.PUBLIC.CRYPTO_DATA;
SELECT * FROM CRYPTO_DB.PUBLIC.CRYPTO_DATA 
WHERE crypto_id = 'bitcoin' 
ORDER BY date DESC LIMIT 10;
```

## Automation

### Daily Schedule
- **Runs automatically:** Every day at 2:00 AM UTC
- **No manual intervention needed**
- **Email alerts:** On failure (configure SMTP in docker-compose.yml)

### Retry Logic
- **Retries:** 2 attempts per task
- **Delay:** 5 minutes between retries
- **Timeout:** 2 hours per task max

## Troubleshooting

### DAG Not Showing?
```bash
# Check if DAG file has errors
docker-compose exec airflow-webserver airflow dags list
docker-compose exec airflow-webserver airflow dags test crypto_etl_pipeline
```

### Task Failed?
1. Click the failed task (red box)
2. Click **Log** button
3. Look for error message at the end
4. Common issues:
   - Missing environment variables (SNOWSQL_PWD, KAGGLE_KEY)
   - Network timeout (CoinGecko API)
   - Data quality check failure

### Check Service Status
```powershell
# List running containers
docker-compose ps

# View logs
docker-compose logs airflow-scheduler
docker-compose logs airflow-webserver
```

### Restart Services
```powershell
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart airflow-scheduler
```

## What's Automated

✅ **Data Extraction:** 4 sources pulled automatically
✅ **Data Transformation:** Clean → Feature → Merge → Export
✅ **Data Loading:** Uploaded to Snowflake with quality checks
✅ **Scheduling:** Runs daily without manual trigger
✅ **Monitoring:** Task status, logs, alerts
✅ **Error Handling:** Automatic retries, failure notifications
✅ **Dependency Management:** Tasks run in correct order

## Performance Metrics

**Typical Run Time:**
- Extract: 2-3 minutes (parallel execution)
- Transform: 1-2 minutes (sequential)
- Load: 30-60 seconds (SnowSQL PUT + COPY)
- **Total: ~4-6 minutes per daily run**

**Data Volume:**
- Input: ~11 cryptocurrencies
- Date Range: Jan 1 - Dec 13, 2025
- Output: ~7,634 rows to Snowflake
- File Size: ~2-3 MB merged dataset

## Next Steps

### 1. Production Deployment (AWS)
```powershell
# Interactive deployment wizard
.\deploy-aws.ps1
```
Choose from:
- **ECS Fargate** (recommended): $60-100/month
- **MWAA** (managed Airflow): $180-300/month
- **EC2** (traditional): $30-50/month

### 2. Add More Data Sources
Edit `dags/crypto_etl_dag.py` to add new tasks:
```python
extract_new_source = BashOperator(
    task_id='extract_new_source',
    bash_command='python extract/new_source.py'
)
```

### 3. Customize Schedule
Change cron expression in DAG:
```python
schedule_interval='0 2 * * *'  # Current: 2 AM daily
# '0 */6 * * *'  # Every 6 hours
# '0 0 * * 0'    # Weekly on Sunday
# '0 0 1 * *'    # Monthly on 1st
```

### 4. Set Up Alerts
Configure SMTP in `docker-compose.yml`:
```yaml
AIRFLOW__SMTP__SMTP_HOST: smtp.gmail.com
AIRFLOW__SMTP__SMTP_USER: your-email@gmail.com
AIRFLOW__SMTP__SMTP_PASSWORD: your-app-password
```

## Success Checklist

- [ ] Airflow UI accessible at http://localhost:8080
- [ ] crypto_etl_pipeline DAG visible and enabled
- [ ] Manual trigger test completed successfully
- [ ] All tasks green (success status)
- [ ] Data verified in Snowflake
- [ ] Schedule set for daily runs
- [ ] Logs reviewed for any warnings
- [ ] Ready for AWS deployment

## Summary

**What You Have:**
- **Fully automated ETL pipeline** running in Docker containers
- **4 parallel data sources** extracted daily
- **Technical indicators** calculated automatically
- **Quality checks** before loading to Snowflake
- **Web UI** for monitoring and control
- **Production-ready** for AWS deployment

**No More Manual Work:**
- ❌ No manual script execution
- ❌ No terminal commands needed
- ❌ No file transfers
- ✅ **Everything runs automatically on schedule**
