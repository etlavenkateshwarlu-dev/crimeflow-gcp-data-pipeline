from google.cloud import bigquery
from utils.bq_utils import load_dataframe

def load_to_bigquery(df, cust, config):
    print("[Stage 4] Start")

    project = config["gcp"]["project_id"]
    dataset = config["bigquery"]["dataset"]

    # dim_customer
    load_dataframe(
        cust,
        f"{project}.{dataset}.dim_customer"
    )

    # fact_transactions (partition + cluster)
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="transaction_date"
        ),
        clustering_fields=["customer_id"]
    )

    load_dataframe(
        df,
        f"{project}.{dataset}.fact_transactions"
        
    )

    # mart_high_risk_activity
    high = df[
        (df["pep_flag"] == True) |
        (df["risk_band"] == "HIGH")
    ]

    load_dataframe(
        high,
        f"{project}.{dataset}.mart_high_risk_activity"
    )

    print("[Stage 4] Completed")