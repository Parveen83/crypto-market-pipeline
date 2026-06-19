select
    coin_id,
    coin_name,
    current_price,
    price_change_percentage_24h
from {{ ref('latest_coin_prices') }}
order by price_change_percentage_24h desc