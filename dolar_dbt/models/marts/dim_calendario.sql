select distinct
    data_cotacao                          as data_key,
    extract(year from data_cotacao)       as ano,
    extract(month from data_cotacao)      as mes,
    strftime(data_cotacao, '%Y-%m')       as ano_mes,
    dayname(data_cotacao)                 as dia_semana
from {{ ref('stg_cotacao') }}