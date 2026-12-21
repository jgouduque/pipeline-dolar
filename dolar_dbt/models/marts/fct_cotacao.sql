select
    data_cotacao as data_key,
    compra,
    venda,
    spread
from {{ ref('stg_cotacao') }}