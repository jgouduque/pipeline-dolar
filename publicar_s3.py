import os
from datetime import date
from pathlib import Path

import boto3
import duckdb

BUCKET = os.environ["S3_BUCKET"]
REGIAO = os.environ["AWS_REGION"]
HOJE = date.today().isoformat()

PASTA = Path("exports_s3")
PASTA.mkdir(exist_ok=True)

con = duckdb.connect("dados.duckdb", read_only=True)
arquivos = {}

# Camada raw: retrato do dia, particionado pela data de execução
raw_local = PASTA / "cotacao_moeda.parquet"
con.execute(f"COPY cotacao_moeda TO '{raw_local}' (FORMAT PARQUET)")
arquivos[raw_local] = (
    f"raw/cotacao_moeda/data_execucao={HOJE}/cotacao_moeda.parquet"
)

# Camada marts: uma pasta por tabela do modelo estrela
for tabela in ["dim_calendario", "dim_moeda", "fct_cotacao"]:
    local = PASTA / f"{tabela}.parquet"
    con.execute(f"COPY {tabela} TO '{local}' (FORMAT PARQUET)")
    arquivos[local] = f"marts/{tabela}/{tabela}.parquet"

con.close()

s3 = boto3.client("s3", region_name=REGIAO)
for local, chave in arquivos.items():
    s3.upload_file(str(local), BUCKET, chave)
    print(f"enviado: s3://{BUCKET}/{chave}")