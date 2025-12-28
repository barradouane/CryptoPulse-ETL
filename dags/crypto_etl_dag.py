"""
Airflow DAG for Cryptocurrency ETL Pipeline.
Orchestrates daily extraction, transformation, and loading of crypto data to Snowflake.
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Default arguments
default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'email': ['alerts@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2),
}

# DAG definition
dag = DAG(
    'crypto_etl_pipeline',
    default_args=default_args,
    description='Daily cryptocurrency data ETL pipeline',
    schedule_interval='0 2 * * *',  # Run daily at 2 AM UTC
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=['crypto', 'etl', 'snowflake'],
)

# Extract tasks
extract_kaggle = BashOperator(
    task_id='extract_kaggle',
    bash_command='cd {{ params.project_root }} && python extract/1_extract_kaggle.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

extract_top100 = BashOperator(
    task_id='extract_top100_cryptos',
    bash_command='cd {{ params.project_root }} && python extract/4_extract_top100_cryptos.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

extract_historical = BashOperator(
    task_id='extract_2025_historical',
    bash_command='cd {{ params.project_root }} && python extract/5_extract_2025_historical.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

extract_news = BashOperator(
    task_id='extract_news_scraping',
    bash_command='cd {{ params.project_root }} && python extract/3_extract_scraping.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

# Transform tasks
clean_data = BashOperator(
    task_id='clean_historical_data',
    bash_command='cd {{ params.project_root }} && python transform/1_clean_historical.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

engineer_features = BashOperator(
    task_id='engineer_features',
    bash_command='cd {{ params.project_root }} && python transform/2_engineer_features.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

merge_datasets = BashOperator(
    task_id='merge_datasets',
    bash_command='cd {{ params.project_root }} && python transform/3_merge_datasets.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

export_analytics = BashOperator(
    task_id='export_analytics',
    bash_command='cd {{ params.project_root }} && python transform/4_export_analytics.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

# Load task
load_snowflake = BashOperator(
    task_id='load_to_snowflake',
    bash_command='cd {{ params.project_root }} && python load/load_actual_data.py',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

# Data quality check
data_quality_check = BashOperator(
    task_id='data_quality_check',
    bash_command='''
    cd {{ params.project_root }} && python -c "
import pandas as pd
df = pd.read_csv('data/merged_crypto_dataset.csv')
assert len(df) > 0, 'Dataset is empty'
assert df['price'].notna().sum() > 0, 'No price data'
print(f'Quality check passed: {len(df)} rows')
"
    ''',
    params={'project_root': str(PROJECT_ROOT)},
    dag=dag,
)

# Define task dependencies
# Extract phase (parallel)
extract_tasks = [extract_kaggle, extract_top100, extract_historical, extract_news]

# Transform phase (sequential)
extract_tasks >> clean_data >> engineer_features >> merge_datasets >> export_analytics

# Load phase
export_analytics >> data_quality_check >> load_snowflake
