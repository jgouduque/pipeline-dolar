# Pipeline de dados de câmbio

![CI](https://github.com/jgouduque/pipeline-dolar/actions/workflows/ci.yml/badge.svg)
![Pipeline diário](https://github.com/jgouduque/pipeline-dolar/actions/workflows/pipeline-diario.yml/badge.svg)

Pipeline de dados (ELT) que coleta as cotações de fechamento do dólar (USD),
do euro (EUR) e da libra (GBP) na API pública PTAX do Banco Central, valida,
carrega em um banco analítico, constrói um modelo estrela com testes de
qualidade e publica os dados em Parquet em um data lake no Amazon S3.
Roda sozinho nos dias úteis pelo GitHub Actions.

## Arquitetura

```
API BCB (PTAX) -> extract -> transform -> validate -> load (DuckDB)
                                                         |
                                  dbt: staging -> marts (dimensões + fato)
                                                         |
                          exportação em Parquet -> Amazon S3 (raw e marts)
                                                         |
                                                  consumo em BI
```

Orquestração com Prefect, testes com pytest e dbt, CI e execução diária com
GitHub Actions, empacotamento em Docker.

## Stack

- Python, pandas e requests
- DuckDB (armazenamento analítico)
- Prefect (orquestração, retentativas e logs)
- dbt com dbt-duckdb (modelagem e testes de dados)
- pytest e GitHub Actions (testes automatizados, CI e agendamento)
- Docker
- AWS: S3 (data lake em Parquet), IAM e boto3

## Decisões de projeto

- **Carga incremental e idempotente, por moeda:** só entram datas posteriores à última carregada de cada moeda.
- **Validação antes da carga:** o fluxo para se os dados violarem as regras (nulos, duplicidades, venda menor que compra).
- **Boletim de fechamento:** a API devolve vários boletins por dia, e o pipeline mantém só o de fechamento.
- **Período dinâmico:** a extração vai de 01/01/2026 até a data de execução.
- **Camadas no dbt:** raw, staging e marts, com testes de qualidade.
- **dbt dentro do fluxo:** `dbt run` e `dbt test` só rodam se a carga terminar bem.
- **Data lake em camadas:** a camada raw guarda um retrato por data de execução, e a camada marts guarda o modelo estrela mais recente.
- **Privilégio mínimo:** o acesso ao S3 usa um usuário IAM com permissão restrita a um único bucket, e as credenciais ficam em segredos do GitHub, nunca no código.

## Modelo de dados

- `fct_cotacao`: compra, venda, spread e variação diária, por data e moeda.
- `dim_calendario`: todos os dias do ano, com ano, mês, dia da semana e indicador de fim de semana.
- `dim_moeda`: código, nome e país de cada moeda.

## Organização no S3

```
raw/cotacao_moeda/data_execucao=AAAA-MM-DD/cotacao_moeda.parquet
marts/dim_calendario/dim_calendario.parquet
marts/dim_moeda/dim_moeda.parquet
marts/fct_cotacao/fct_cotacao.parquet
```

Uma pasta por tabela, para que ferramentas de consulta sobre data lake leiam cada tabela como um conjunto de arquivos.

## Execução automática

- **CI** (`ci.yml`): a cada push, roda os testes com pytest e valida a construção da imagem Docker.
- **Pipeline diário** (`pipeline-diario.yml`): de segunda a sexta, executa o pipeline, exporta o modelo estrela, publica os dados no S3 e guarda os arquivos gerados como artefato. Também pode ser disparado manualmente.

Segredos necessários no repositório (Settings > Secrets and variables > Actions):
`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` e `S3_BUCKET`.

## Como rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
prefect server start        # em outro terminal, e deixe aberto
python pipeline.py
```

- Testes: `python -m pytest -v`
- Consulta rápida: `python consulta.py`
- Exportação do modelo estrela: `python exportar.py`
- Publicação no S3 (requer as variáveis de ambiente acima): `python publicar_s3.py`

Com Docker:

```bash
docker build -t pipeline-dolar .
touch dados.duckdb
docker run --rm -v "$(pwd)/dados.duckdb:/app/dados.duckdb" pipeline-dolar
```

## Próximos passos

- Consulta analítica sobre o data lake com Amazon Athena
- Orquestração com Apache Airflow
- Processamento e catálogo com Databricks
- Autenticação do GitHub Actions na AWS por OIDC, sem chaves de longa duração