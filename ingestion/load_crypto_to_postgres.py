from datetime import datetime
import requests
import psycopg2
import logging
from airflow.hooks.base import BaseHook

def extract_data():

    url = (
        "https://api.coingecko.com/api/v3/coins/markets"
        "?vs_currency=usd"
        "&order=market_cap_desc"
        "&per_page=10"
        "&page=1"
        "&sparkline=false"
    )

    response = requests.get(url)

    if response.status_code != 200:
        raise Exception(
            f"API request failed with status code {response.status_code}"
        )
    logging.info(f"Extracted {len(response.json())} records")
    return response.json()


def transform_data(data):

    records = []
    extraction_timestamp = datetime.now()
    for coin in data:
        records.append(
            (
                coin["id"],
                coin["symbol"],
                coin["name"],
                coin["current_price"],
                coin["market_cap"],
                coin["total_volume"],
                coin["price_change_percentage_24h"],
                extraction_timestamp
            )
        )
    logging.info(f"Inserted {len(data)} records into raw.crypto_market_data")
    return records

#for testing purposes, added the credentials here
#but when the airflow runs inside the dokcer container, there wont b port 5433
#so we created a conection in the airflow container to the postgres container and used the default port 5432
#so commenting below code and using the airflow connection instead
def load_data(records):

    # conn = psycopg2.connect(
    #     host="localhost",
    #     database="crypto_dw",
    #     user="crypto_user",
    #     password="crypto_pass",
    #     port=5433  # for laptop
    # )
    connection = BaseHook.get_connection("postgres_dw")

    # Credentials stored in Airflow with id postgres_dw, port 5432, host crypto-postgres-dw
    conn = psycopg2.connect(
        host=connection.host,
        database=connection.schema,
        user=connection.login,
        password=connection.password,
        port=connection.port
    )
    cursor = conn.cursor()

    insert_sql = """
    INSERT INTO raw.crypto_market_data (
        coin_id,
        symbol,
        coin_name,
        current_price,
        market_cap,
        total_volume,
        price_change_percentage_24h,
        extraction_timestamp
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    cursor.executemany(insert_sql, records)

    conn.commit()

    #print(f"{len(records)} rows inserted successfully.")
    logging.info(f"{len(records)} rows inserted successfully.")

    cursor.close()
    conn.close()


def main():

    data = extract_data()

    records = transform_data(data)

    load_data(records)


if __name__ == "__main__":
    main()