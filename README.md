# Pipeline da cotação do dólar

Pipeline de dados (ELT) que coleta a cotação diária do dólar (PTAX) da API
pública do Banco Central, valida, carrega em um banco analítico e constrói
um modelo estrela para consumo em BI.

## Arquitetura

```
API BCB (PTAX) -> extract -> transform -> validate -> load (DuckDB)
                                                         |
                                       dbt: staging -> marts (dim + fato)
                                                         |
                                             exportação -> Power BI
```

Orquestração com Prefect. Execução empacotada em Docker.

## Stack

- Python, pandas e requests
- DuckDB (armazenamento analítico local)
- Prefect (orquestração, retentativas e logs)
- dbt com dbt-duckdb (modelagem e testes)
- Docker

## Decisões de projeto

- **Carga incremental e idempotente:** só entram datas posteriores à última carregada.
- **Validação antes da carga:** o fluxo para se os dados violarem as regras.
- **Camadas no dbt:** raw, staging e marts, com testes de qualidade.
- **dbt dentro do fluxo:** `dbt run` e `dbt test` só rodam se a carga terminar bem.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py
```

Com Docker:

```bash
docker build -t pipeline-dolar .
touch dados.duckdb
docker run --rm -v "$(pwd)/dados.duckdb:/app/dados.duckdb" pipeline-dolar
```

Consulta rápida: `python consulta.py`. Exportação do modelo: `python exportar.py`.

## Modelo de dados

- `fct_cotacao`: compra, venda, spread e variação diária, por data.
- `dim_calendario`: ano, mês, ano-mês e dia da semana.

## Próximos passos

- Dimensão de moedas e novas cotações
- Calendário completo (todos os dias) para inteligência de tempo em DAX
- Agendamento em servidor ou nuvem
- CI com GitHub Actions

