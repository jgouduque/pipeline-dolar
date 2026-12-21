select
    data_cotacao as data_key,
    compra,
    venda,
    spread,
    variacao_dia
from {{ ref('stg_cotacao') }}