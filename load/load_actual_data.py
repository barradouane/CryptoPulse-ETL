"""
Load cryptocurrency data to Snowflake using SnowSQL CLI.
Automates the complete ETL load process: upload to stage, copy to table, verify.
"""

import subprocess
import os
from pathlib import Path
from shutil import which
from dotenv import load_dotenv

load_dotenv()

# Resolve SnowSQL path cross-platform (env → PATH → defaults)
def resolve_snowsql_path():
    candidates = [
        os.getenv("SNOWSQL_PATH"),
        which("snowsql"),
        r"C:\\Program Files\\Snowflake SnowSQL\\snowsql.exe",
        "/usr/local/bin/snowsql",
        "/opt/snowflake/snowsql/bin/snowsql",
    ]
    for p in candidates:
        if p and Path(p).exists():
            return p
    # If which found a command without filesystem check, allow it
    if candidates[1]:
        return candidates[1]
    return None

SNOWSQL_PATH = resolve_snowsql_path()
WORKSPACE_DIR = Path(__file__).parent.parent
DATA_FILE = WORKSPACE_DIR / "data" / "merged_crypto_dataset.csv"

# Snowflake connection
ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
USER = os.getenv("SNOWFLAKE_USER")
PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
DATABASE = os.getenv("SNOWFLAKE_DATABASE", "CRYPTO_DB")
SCHEMA = os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC")
WAREHOUSE = os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH")


def run_snowsql(sql_file=None, query=None):
    env = os.environ.copy()
    env["SNOWSQL_PWD"] = PASSWORD
    env["SNOWSQL_ACCOUNT"] = ACCOUNT
    env["SNOWSQL_USER"] = USER
    env["SNOWSQL_DATABASE"] = DATABASE
    env["SNOWSQL_SCHEMA"] = SCHEMA
    env["SNOWSQL_WAREHOUSE"] = WAREHOUSE

    if not SNOWSQL_PATH:
        return False, "SnowSQL CLI not found. Set SNOWSQL_PATH or add 'snowsql' to PATH."

    cmd = [SNOWSQL_PATH, "-o", "output_format=psql", "-o", "friendly=false"]

    if sql_file:
        cmd.extend(["-f", sql_file])
    elif query:
        cmd.extend(["-q", query])
    else:
        return False, "Must provide sql_file or query"

    result = subprocess.run(cmd, env=env, capture_output=True, text=True)

    if result.returncode == 0:
        return True, result.stdout
    else:
        return False, result.stderr


def main():
    print("\n" + "="*60)
    print("LOADING CRYPTO DATA TO SNOWFLAKE")
    print("="*60 + "\n")

    print(f"Using SnowSQL at: {SNOWSQL_PATH or 'NOT FOUND'}")

    # Step 1: Test connection
    print("→ Testing connection...")
    success, output = run_snowsql(query="SELECT CURRENT_USER(), CURRENT_DATABASE();")
    if success:
        print("✓ Connected to Snowflake")
    else:
        print(f"✗ Connection failed: {output}")
        return

    # Step 2: Create table with correct schema (10 columns)
    print("\n→ Creating table crypto_data...")
    create_table_sql = """
CREATE TABLE IF NOT EXISTS crypto_data (
    date DATE,
    crypto_id VARCHAR(50),
    price FLOAT,
    market_cap FLOAT,
    volume FLOAT,
    timestamp BIGINT,
    open FLOAT,
    high FLOAT,
    low FLOAT,
    close FLOAT
);
    """

    sql_file = WORKSPACE_DIR / "load" / "create_table.sql"
    sql_file.write_text(create_table_sql)

    success, output = run_snowsql(sql_file=str(sql_file))
    if success:
        print("✓ Table created")
    else:
        print(f"✗ Table creation failed: {output}")
        return

    # Step 3: Create stage
    print("\n→ Creating stage...")
    success, output = run_snowsql(query="CREATE STAGE IF NOT EXISTS @crypto_stage;")
    if success:
        print("✓ Stage created")

    # Step 4: Upload file to stage
    print(f"\n→ Uploading {DATA_FILE.name}...")

    data_file_unix = str(DATA_FILE).replace("\\", "/")

    put_sql = f"""
PUT file://{data_file_unix} @crypto_stage AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
    """

    sql_file = WORKSPACE_DIR / "load" / "upload.sql"
    sql_file.write_text(put_sql)

    success, output = run_snowsql(sql_file=str(sql_file))
    if success:
        print(f"✓ File uploaded")
        print(output)
    else:
        print(f"✗ Upload failed: {output}")
        return

    # Step 5: Copy data from stage to table
    print("\n→ Loading data into table...")
    copy_sql = f"""
COPY INTO crypto_data
FROM @crypto_stage/{DATA_FILE.name}
FILE_FORMAT = (
    TYPE = 'CSV' 
    FIELD_OPTIONALLY_ENCLOSED_BY = '"' 
    SKIP_HEADER = 1
    ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE
)
ON_ERROR = 'CONTINUE';
    """

    sql_file = WORKSPACE_DIR / "load" / "copy_data.sql"
    sql_file.write_text(copy_sql)

    success, output = run_snowsql(sql_file=str(sql_file))
    if success:
        print("✓ Data loaded")
        print(output)
    else:
        print(f"✗ Load failed: {output}")
        return

    # Step 6: Verify
    print("\n→ Verifying data...")
    verify_sql = """
SELECT 
    COUNT(*) as total_rows,
    COUNT(DISTINCT crypto_id) as unique_cryptos,
    MIN(date) as first_date,
    MAX(date) as last_date,
    AVG(price) as avg_price
FROM crypto_data;

SELECT * FROM crypto_data LIMIT 5;
    """

    sql_file = WORKSPACE_DIR / "load" / "verify.sql"
    sql_file.write_text(verify_sql)

    success, output = run_snowsql(sql_file=str(sql_file))
    if success:
        print("✓ Verification complete")
        print(output)

    print("\n" + "="*60)
    print("✓ LOAD COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"\nData loaded into: {DATABASE}.{SCHEMA}.CRYPTO_DATA")
    print(f"Total records: Check output above")
    print("\nYou can now query your data in Snowflake:")
    print("  SELECT * FROM crypto_data LIMIT 10;")


if __name__ == "__main__":
    main()
