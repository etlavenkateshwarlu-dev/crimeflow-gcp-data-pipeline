from utils.config_loader import load_config
from stages import ingest
from stages import cleanse
from stages.enrich import enrich
from stages.load import load_to_bigquery

from prefect import flow, task
from datetime import datetime
import pandas as pd
from utils.bq_utils import load_dataframe


# ===== NEW CODE: TASK DEFINITIONS =====
@task
def ingest_task(config):
    return ingest.ingest_and_validate(config)

@task
def cleanse_task(tx, cust, config):
    return cleanse.cleanse(tx, cust, config)

@task
def enrich_task(tx, cust, config):
    return enrich(tx, cust, config)

@task
def load_task(df, cust, config):
    load_to_bigquery(df, cust, config)


# ===== NEW CODE: PIPELINE AUDIT LOG =====
def log_pipeline_run(status, tx_count, cust_count, config):

    log_df = pd.DataFrame([{
        "run_time": datetime.now(),
        "status": status,
        "tx_count": tx_count,
        "cust_count": cust_count
    }])

    load_dataframe(
        log_df,
        f"{config['bigquery']['dataset']}.pipeline_quality_log"
    )


# ===== UPDATED PIPELINE WITH PREFECT FLOW =====
@flow
def run_pipeline():
    config = load_config()

    print("🚀 Pipeline Started")

    try:
        # ===== TASK EXECUTION =====
        tx, cust = ingest_task(config)
        tx, cust = cleanse_task(tx, cust, config)
        df = enrich_task(tx, cust, config)
        load_task(df, cust, config)

        # ===== NEW CODE: SUCCESS LOG =====
        log_pipeline_run("SUCCESS", len(tx), len(cust), config)

        print("✅ Pipeline Completed")

    except Exception as e:
        print(f"❌ Pipeline Failed: {e}")

        # ===== NEW CODE: FAILURE LOG =====
        log_pipeline_run("FAILED", 0, 0, config)

        raise


# ===== ENTRY POINT =====
if __name__ == "__main__":
    run_pipeline()