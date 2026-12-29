import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
import requests
from prefect import flow, task

MOEDAS = ["USD", "EUR", "GBP"]

URL_BASE = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,"
    "dataFinalCotacao=@dataFinalCotacao)"
    "?@moeda='{moeda}'&@dataInicial='01-01-2026'"
    "&@dataFinalCotacao='{fim}'&$format=json"
)

PASTA_DBT = Path(__file__).parent / "dolar_dbt"
DBT = os.path.join(os.path.dirname(sys.executable), "dbt")


@task(retries=3, retry_delay_seconds=10)
def extract(moeda: str) -> list[dict]:
    fim = date.today().strftime("%m-%d-%Y")
    resp = requests.get(URL_BASE.format(moeda=moeda, fim=fim), timeout=30)
    resp.raise_for_status()
    return resp.json()["value"]


@task
def transform(raw: list[dict], moeda: str) -> pd.DataFrame:
    assert raw, f"a API não devolveu dados para {moeda}"
    df = pd.DataFrame(raw)
    df = df[df["tipoBoletim"].str.startswith("Fechamento")].copy()
    df["data"] = pd.to_datetime(df["dataHoraCotacao"]).dt.date
    df["moeda"] = moeda
    df = df.rename(columns={"cotacaoCompra": "compra", "cotacaoVenda": "venda"})
    df = df[["moeda", "data", "compra", "venda"]]
    df = (
        df.drop_duplicates(["moeda", "data"])
        .sort_values("data")
        .reset_index(drop=True)
    )
    return df


@task
def validate(df: pd.DataFrame) -> pd.DataFrame:
    assert len(df) > 0, "nenhuma linha após a transformação"
    assert not df.duplicated(["moeda", "data"]).any(), "há moeda/data duplicada"
    assert df[["compra", "venda"]].notna().all().all(), "há valores nulos"
    assert (df["venda"] > 0).all(), "há vendas não positivas"
    assert (df["venda"] >= df["compra"]).all(), "venda menor que compra"
    return df


@task
def load(df: pd.DataFrame) -> int:
    con = duckdb.connect("dados.duckdb")
    con.execute("""
        CREATE TABLE IF NOT EXISTS cotacao_moeda (
            moeda VARCHAR, data DATE, compra DOUBLE, venda DOUBLE
        )
    """)
    con.execute("""
        INSERT INTO cotacao_moeda
        SELECT d.moeda, d.data, d.compra, d.venda
        FROM df d
        WHERE d.data > COALESCE(
            (SELECT MAX(c.data) FROM cotacao_moeda c WHERE c.moeda = d.moeda),
            DATE '1900-01-01'
        )
    """)
    n = con.execute("SELECT COUNT(*) FROM cotacao_moeda").fetchone()[0]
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
def etl_cambio():
    frames = []
    for moeda in MOEDAS:
        raw = extract(moeda)
        df = transform(raw, moeda)
        frames.append(validate(df))
    df = pd.concat(frames, ignore_index=True)
    n = load(df)
    print(f"{len(df)} linhas validadas, {n} na tabela cotacao_moeda")
    dbt_run()
    dbt_test()


if __name__ == "__main__":
    etl_cambio()