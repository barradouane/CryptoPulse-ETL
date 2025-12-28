FROM apache/airflow:2.8.1-python3.11

USER root

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    unixodbc-dev \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Install SnowSQL
RUN curl -O https://sfc-repo.snowflakecomputing.com/snowsql/bootstrap/1.2/linux_x86_64/snowsql-1.2.28-linux_x86_64.bash \
    && SNOWSQL_DEST=/usr/local/snowsql SNOWSQL_LOGIN_SHELL=~/.bashrc bash snowsql-1.2.28-linux_x86_64.bash \
    && rm snowsql-1.2.28-linux_x86_64.bash \
    && ln -s /usr/local/snowsql/snowsql /usr/local/bin/snowsql

USER airflow

# Copy requirements
COPY requirements.txt /tmp/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copy project files
COPY --chown=airflow:root extract/ ${AIRFLOW_HOME}/extract/
COPY --chown=airflow:root transform/ ${AIRFLOW_HOME}/transform/
COPY --chown=airflow:root load/ ${AIRFLOW_HOME}/load/
COPY --chown=airflow:root dags/ ${AIRFLOW_HOME}/dags/

# Create data directory
RUN mkdir -p ${AIRFLOW_HOME}/data

# Set working directory
WORKDIR ${AIRFLOW_HOME}
