from pipeline import etl_dolar

if __name__ == "__main__":
    etl_dolar.serve(name="dolar-diario", cron="0 8 * * *")