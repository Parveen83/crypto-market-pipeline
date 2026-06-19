with ranked as (

    select *,
           row_number() over (
               partition by coin_id
               order by extraction_timestamp desc
           ) as rn

    from {{ ref('stg_crypto_market_data') }}

)

select *
from ranked
where rn = 1