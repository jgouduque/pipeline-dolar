import duckdb

con = duckdb.connect("dados.duckdb")

print("Últimas 5 cotações:")
print(con.execute("""
    SELECT data, compra, venda
    FROM cotacao_dolar
    ORDER BY data DESC
    LIMIT 5
""").fetchdf())

print("\nMédia de venda por mês:")
print(con.execute("""
    SELECT strftime(data, '%Y-%m') AS mes,
           ROUND(AVG(venda), 4)    AS venda_media,
           ROUND(MAX(venda), 4)    AS venda_maxima
    FROM cotacao_dolar
    GROUP BY mes
    ORDER BY mes
""").fetchdf())

con.close()
