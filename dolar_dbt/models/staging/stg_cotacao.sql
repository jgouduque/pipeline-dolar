select
    cast(data as date)        as data_cotacao,
    compra,
    venda,
    round(venda - compra, 4)  as spread
from {{ source('raw', 'cotacao_dolar') }}