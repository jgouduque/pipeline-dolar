import duckdb

con = duckdb.connect("dados.duckdb")

print("Últimas cotações por moeda:")
print(con.execute("""
    SELECT m.moeda_key AS moeda, f.data_key AS data, f.compra, f.venda
    FROM fct_cotacao f
    JOIN dim_moeda m ON m.moeda_key = f.moeda_key
    QUALIFY ROW_NUMBER() OVER (PARTITION BY f.moeda_key ORDER BY f.data_key DESC) <= 2
    ORDER BY m.moeda_key, f.data_key DESC
""").fetchdf())

print("\nVenda média por mês e moeda:")
print(con.execute("""
    SELECT c.ano_mes, f.moeda_key AS moeda, ROUND(AVG(f.venda), 4) AS venda_media
    FROM fct_cotacao f
    JOIN dim_calendario c ON c.data_key = f.data_key
    GROUP BY c.ano_mes, f.moeda_key
    ORDER BY c.ano_mes, f.moeda_key
""").fetchdf())

con.close()