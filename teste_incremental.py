import duckdb

con = duckdb.connect("dados.duckdb")

antes = con.execute("SELECT COUNT(*) FROM cotacao_dolar").fetchone()[0]
con.execute("DELETE FROM cotacao_dolar WHERE data >= DATE '2026-12-01'")
depois = con.execute("SELECT COUNT(*) FROM cotacao_dolar").fetchone()[0]

print("Linhas antes do DELETE:", antes)
print("Linhas depois do DELETE:", depois)
con.close()