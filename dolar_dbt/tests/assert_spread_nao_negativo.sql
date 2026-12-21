select *
from {{ ref('fct_cotacao') }}
where spread < 0