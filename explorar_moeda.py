import requests

URL = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,"
    "dataFinalCotacao=@dataFinalCotacao)"
    "?@moeda='EUR'&@dataInicial='12-01-2026'"
    "&@dataFinalCotacao='12-10-2026'&$format=json"
)

dados = requests.get(URL, timeout=30).json()["value"]
print(len(dados), "registros")
print(list(dados[0].keys()))
print(sorted({d["tipoBoletim"] for d in dados}))
print(dados[0])