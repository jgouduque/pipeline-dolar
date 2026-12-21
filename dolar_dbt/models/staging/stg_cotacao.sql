with base as (
    select
        cast(data as date) as data_cotacao,
        compra,
        venda
    from {{ source('raw', 'cotacao_dolar') }}
)

select
    data_cotacao,
    compra,
    venda,
    round(venda - compra, 4) as spread,
    round(venda - lag(venda) over (order by data_cotacao), 4) as variacao_dia
from base