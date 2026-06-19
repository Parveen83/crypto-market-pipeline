select
    coin_id,
    coin_name,
    market_cap,
    rank() over (
        order by market_cap desc
    ) as market_cap_rank
from {{ ref('latest_coin_prices') }}