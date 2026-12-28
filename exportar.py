from pathlib import Path

import duckdb

Path("exports").mkdir(exist_ok=True)
con = duckdb.connect("dados.duckdb", read_only=True)

for tabela in ["dim_calendario", "dim_moeda", "fct_cotacao"]:
    con.execute(f"COPY {tabela} TO 'exports/{tabela}.csv' (HEADER, DELIMITER ',')")
    con.execute(f"COPY {tabela} TO 'exports/{tabela}.parquet' (FORMAT PARQUET)")
    print(tabela, "exportada")

con.close()