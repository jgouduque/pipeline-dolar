import requests

URL = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoDolarPeriodo(dataInicial=@di,dataFinalCotacao=@df)"
    "?@di='01-01-2026'&@df='12-31-2026'&$format=json"
)

def extract():
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    return resp.json()["value"]

if __name__ == "__main__":
    dados = extract()
    print(f"{len(dados)} registros")
    print(dados[0])

  
