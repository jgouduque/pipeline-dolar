import duckdb
import pandas as pd
import requests
from prefect import flow, task

URL = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoDolarPeriodo(dataInicial=@di,dataFinalCotacao=@df)"
    "?@di='01-01-2026'&@df='12-31-2026'&$format=json"
)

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

@flow(log_prints=True)
def etl_dolar():
    raw = extract()
    df = transform(raw)
    df = validate(df)
    n = load(df)
    print(f"{len(raw)} extraídos, {len(df)} validados, {n} na tabela")

if __name__ == "__main__":
    etl_dolar()