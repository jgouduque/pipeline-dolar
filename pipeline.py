import os
import subprocess
import sys
from pathlib import Path

import duckdb
import pandas as pd
import requests
from prefect import flow, task

URL = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoDolarPeriodo(dataInicial=@di,dataFinalCotacao=@df)"
    "?@di='01-01-2026'&@df='12-31-2026'&$format=json"
)

PASTA_DBT = Path(__file__).parent / "dolar_dbt"
DBT = os.path.join(os.path.dirname(sys.executable), "dbt")


@task(retries=3, retry_delay_seconds=10)
def extract() -> list[dict]:
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    return resp.json()["value"]


@task
def transform(raw: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(raw)
    df["data"] = pd.to_datetime(df["dataHoraCotacao"]).dt.date
    df = df.rename(columns={"cotacaoCompra": "compra", "cotacaoVenda": "venda"})
    df = df[["data", "compra", "venda"]]
    df = df.drop_duplicates("data").sort_values("data").reset_index(drop=True)
    return df


@task
def validate(df: pd.DataFrame) -> pd.DataFrame:
    assert len(df) > 0, "nenhuma linha após a transformação"
    assert df["data"].is_unique, "há datas duplicadas"
    assert df[["compra", "venda"]].notna().all().all(), "há valores nulos"
    assert (df["venda"] > 0).all(), "há vendas não positivas"
    assert (df["venda"] >= df["compra"]).all(), "venda menor que compra"
    return df


@task
def load(df: pd.DataFrame) -> int:
    con = duckdb.connect("dados.duckdb")
    con.execute("""
        CREATE TABLE IF NOT EXISTS cotacao_dolar (
            data DATE, compra DOUBLE, venda DOUBLE
        )
    """)
    con.execute("""
        INSERT INTO cotacao_dolar
        SELECT data, compra, venda FROM df
        WHERE data > (SELECT COALESCE(MAX(data), DATE '1900-01-01')
                      FROM cotacao_dolar)
    """)
    n = con.execute("SELECT COUNT(*) FROM cotacao_dolar").fetchone()[0]
    con.close()
    return n


def executar_dbt(comando: str) -> None:
    resultado = subprocess.run(
        [DBT, comando, "--profiles-dir", "."],
        cwd=PASTA_DBT,
        capture_output=True,
        text=True,
    )
    print(resultado.stdout)
    if resultado.returncode != 0:
        print(resultado.stderr)
        raise RuntimeError(f"dbt {comando} falhou")


@task
def dbt_run() -> None:
    executar_dbt("run")


@task
def dbt_test() -> None:
    executar_dbt("test")


@flow(log_prints=True)
def etl_dolar():
    raw = extract()
    df = transform(raw)
    df = validate(df)
    n = load(df)
    print(f"{len(raw)} extraídos, {len(df)} validados, {n} na tabela")
    dbt_run()
    dbt_test()


if __name__ == "__main__":
    etl_dolar()