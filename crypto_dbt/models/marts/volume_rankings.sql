select
    coin_id,
    coin_name,
    total_volume,
    rank() over (
        order by total_volume desc
    ) as volume_rank
from {{ ref('latest_coin_prices') }}