with base as (
    select
        moeda,
        cast(data as date) as data_cotacao,
        compra,
        venda
    from {{ source('raw', 'cotacao_moeda') }}
)

select
    moeda,
    data_cotacao,
    compra,
    venda,
    round(venda - compra, 4) as spread,
    round(
        venda - lag(venda) over (partition by moeda order by data_cotacao),
        4
    ) as variacao_dia
from base