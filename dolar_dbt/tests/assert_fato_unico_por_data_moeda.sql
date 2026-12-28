select data_key, moeda_key, count(*) as linhas
from {{ ref('fct_cotacao') }}
group by data_key, moeda_key
having count(*) > 1