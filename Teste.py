import os

PASTA_DADOS = os.environ.get("ETL_PASTA_DADOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "ENTRADA", "WFM")

arquivos = [f for f in os.listdir(PASTA_DADOS)
            if f.endswith(".xlsx") or f.endswith(".xls")]

print(arquivos)