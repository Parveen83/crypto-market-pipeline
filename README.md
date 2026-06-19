# Crypto Market Data Pipeline

## Project Overview

This project implements an end-to-end data engineering pipeline that extracts cryptocurrency market data from the CoinGecko API, loads it into PostgreSQL, and transforms it using dbt. The entire workflow is orchestrated using Apache Airflow running in Docker containers.

The project includes automated schema creation, raw table creation, ETL ingestion, and dbt transformations, allowing a fresh database to be rebuilt from scratch through a single Airflow DAG run.

## Architecture

CoinGecko API
↓
Airflow ETL Pipeline
↓
PostgreSQL (Raw Layer)
↓
dbt Transformations
↓
Analytics Layer (Views)

## Tech Stack

* Apache Airflow
* PostgreSQL
* dbt Core
* Docker & Docker Compose
* Python
* CoinGecko API

## Project Structure

```text
crypto-market-pipeline/
│
├── airflow/
│   ├── dags/
│   ├── config/
│   ├── logs/
│   └── plugins/
│
├── crypto_dbt/
│   ├── models/
│   ├── macros/
│   ├── seeds/
│   ├── snapshots/
│   └── tests/
│
├── ingestion/
│   └── load_crypto_to_postgres.py
│
├── sql/
│   └── ddl/
│
├── docker-compose.yaml
├── requirements.txt
└── README.md
```

## Data Flow

### 1. Extract

Airflow calls the CoinGecko API and retrieves cryptocurrency market data.

### 2. Transform

The ingestion script formats the API response and adds an extraction timestamp.

### 3. Load

Data is loaded into:

```sql
raw.crypto_market_data
```

### 4. dbt Transformations

dbt reads data from the raw layer and creates analytical models in the analytics schema.

## Database Layers

### Raw Layer

Table:

```sql
raw.crypto_market_data
```

Stores data directly loaded from the API.

### Staging Layer

View:

```sql
analytics.stg_crypto_market_data
```

Performs initial cleaning and standardization.

### Mart Layer

Views:

```sql
analytics.latest_coin_prices
analytics.market_cap_rankings
analytics.top_gainers
analytics.volume_rankings
```

Used for analytics and reporting.

## Materialization Strategy

Current dbt models are materialized as views.

```jinja
{{ config(materialized='view') }}
```

Benefits:

* No duplicated data storage
* Always reflects latest source data
* Suitable for small to medium datasets

For large-scale production workloads, incremental models or tables may be preferred.

## Airflow Workflow

```text
create_schemas
        ↓
create_raw_table
        ↓
run_crypto_etl
        ↓
run_dbt
```

### Tasks

#### create_schemas

Creates:

```sql
raw
analytics
```

schemas if they do not exist.

#### create_raw_table

Creates:

```sql
raw.crypto_market_data
```

table if it does not exist.

#### run_crypto_etl

* Extracts data from CoinGecko API
* Transforms records
* Loads records into PostgreSQL

#### run_dbt

Executes:

```bash
dbt run
```

to build analytics models.

## dbt Profile Configuration

### dbt Profile Location

The project uses a dedicated `profiles.yml` file stored in:

```text
airflow/config/profiles.yml
```

This folder is mounted into the Airflow containers through Docker Compose:

```yaml
- ./airflow/config:/opt/airflow/config
```

This allows dbt commands executed from Airflow to access the profile configuration inside the container.

For local development, dbt can also use:

```text
C:\Users\<username>\.dbt\profiles.yml
```

However, Airflow runs dbt inside Docker containers, so the container-accessible profile location should be used for automated execution.

### Example Container Path

```text
/opt/airflow/config/profiles.yml
```

### Notes

* Local dbt execution uses the developer's local profile.
* Airflow dbt execution uses the mounted profile inside the Docker container.
* The repository should not contain personal credentials, passwords, or tokens.
* If sharing the project, provide a `profiles.yml.example` template instead of committing sensitive credentials.

A dbt profile is required.

Example:

```yaml
crypto_dbt:
  outputs:
    dev:
      type: postgres
      host: localhost
      user: crypto_user
      pass: crypto_pass
      port: 5433
      dbname: crypto_dw
      schema: analytics
      threads: 1

  target: dev
```

Note:

* Local development uses localhost:5433.
* When running inside Docker, use the PostgreSQL container hostname and port 5432.

## Running the Project

### Start Containers

```bash
docker compose up -d
```

### Trigger Pipeline

Open Airflow UI and run:

```text
crypto_market_pipeline
```

### Validate Data

```sql
SELECT COUNT(*)
FROM raw.crypto_market_data;
```

```sql
SELECT COUNT(*)
FROM analytics.latest_coin_prices;
```

## Key Learnings

* Building ETL pipelines with Airflow
* Loading API data into PostgreSQL
* Using dbt for transformations
* Creating staging and mart layers
* Docker-based local development
* Airflow and dbt integration

## Future Enhancements

* Incremental dbt models
* Data quality checks
* CI/CD integration
* Cloud deployment (AWS)
* Data warehouse migration
* Monitoring and alerting

## Author

Parveen

Built as a hands-on Data Engineering project using Airflow, PostgreSQL, Docker, Python, and dbt.