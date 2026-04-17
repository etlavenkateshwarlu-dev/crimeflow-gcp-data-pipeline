from utils.config_loader import load_config
from stages.ingest import ingest_and_validate
from stages.cleanse import cleanse
from stages.enrich import enrich
from stages.load import load_to_bigquery

def run_pipeline():
    config = load_config()

    print("Pipeline Started !!!")

    tx, cust = ingest_and_validate(config)

    tx, cust = cleanse(tx, cust, config)

    df = enrich(tx, cust, config)

    load_to_bigquery(df, cust, config)

    print("✅ Pipeline Completed")

if __name__ == "__main__":
    run_pipeline()