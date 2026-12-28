# Pipeline de dados de câmbio

![CI](https://github.com/jgouduque/pipeline-dolar/actions/workflows/ci.yml/badge.svg)

Pipeline de dados (ELT) que coleta as cotações de fechamento do dólar (USD),
do euro (EUR) e da libra (GBP) na API pública PTAX do Banco Central, valida,
carrega em um banco analítico e constrói um modelo estrela para consumo em BI.

## Arquitetura

```
API BCB (PTAX) -> extract -> transform -> validate -> load (DuckDB)
                                                         |
                                       dbt: staging -> marts (dimensões + fato)
                                                         |
                                             exportação -> Power BI
```

Orquestração com Prefect, testes com pytest e dbt, CI com GitHub Actions,
execução empacotada em Docker.

## Stack

- Python, pandas e requests
- DuckDB (armazenamento analítico local)
- Prefect (orquestração, retentativas e logs)
- dbt com dbt-duckdb (modelagem e testes de dados)
- pytest e GitHub Actions (testes automatizados e CI)
- Docker

## Decisões de projeto

- **Carga incremental e idempotente, por moeda:** só entram datas posteriores à última carregada de cada moeda.
- **Validação antes da carga:** o fluxo para se os dados violarem as regras.
- **Camadas no dbt:** raw, staging e marts, com testes de qualidade.
- **Boletim de fechamento:** a API devolve vários boletins por dia, e o pipeline mantém só o de fechamento.
- **dbt dentro do fluxo:** `dbt run` e `dbt test` só rodam se a carga terminar bem.

## Modelo de dados

- `fct_cotacao`: compra, venda, spread e variação diária, por data e moeda.
- `dim_calendario`: todos os dias do ano, com ano, mês, dia da semana e indicador de fim de semana.
- `dim_moeda`: código, nome e país de cada moeda.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
prefect server start        # em outro terminal, e deixe aberto
python pipeline.py
```

Testes: `python -m pytest -v`. Consulta rápida: `python consulta.py`.
Exportação do modelo: `python exportar.py`.

Com Docker:

```bash
docker build -t pipeline-dolar .
touch dados.duckdb
docker run --rm -v "$(pwd)/dados.duckdb:/app/dados.duckdb" pipeline-dolar
```

## Próximos passos

- Mais moedas e novas fontes
- Agendamento em servidor ou nuvem
- Orquestração com Airflow e armazenamento em nuvem