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