import sys

sys.path.append("/opt/airflow")

from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator


from ingestion.load_crypto_to_postgres import (
    extract_data,
    transform_data,
    load_data
)



def run_pipeline():
    data = extract_data()
    records = transform_data(data)
    load_data(records)
# dbt project path (centralized → avoids repetition)
DBT_PROJECT_DIR = "/opt/airflow/crypto_dbt"

with DAG(
    dag_id="crypto_market_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    tags=["crypto"],
) as dag:
    create_schemas = SQLExecuteQueryOperator(
    task_id="create_schemas",
    conn_id="postgres_dw",
    sql="""
        CREATE SCHEMA IF NOT EXISTS raw;
        CREATE SCHEMA IF NOT EXISTS analytics;
    """
    )

    create_raw_table = SQLExecuteQueryOperator(
    task_id="create_raw_table",
    conn_id="postgres_dw",
    sql="""
        CREATE TABLE IF NOT EXISTS raw.crypto_market_data (
            coin_id VARCHAR(100),
            symbol VARCHAR(20),
            coin_name VARCHAR(100),
            current_price NUMERIC(18,2),
            market_cap BIGINT,
            total_volume BIGINT,
            price_change_percentage_24h NUMERIC(10,2),
            extraction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """
    )

    test = PythonOperator(
        task_id="run_crypto_etl",
        python_callable=run_pipeline,
    )

    run_dbt = BashOperator(
    task_id="run_dbt",
    bash_command="""
    cd /opt/airflow/crypto_dbt &&
    dbt run --profiles-dir /opt/airflow/config
    """
    )

    create_schemas >> create_raw_table >> test >> run_dbt