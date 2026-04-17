from google.cloud import bigquery

def load_dataframe(df, table_id):
    client = bigquery.Client()

    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE"
    )

    # Partitioning
    if "mart_high_risk_activity" in table_id:
        job_config.time_partitioning = bigquery.TimePartitioning(
            field="transaction_date"
        )

    # Clustering
    if "fact_transactions" in table_id:
        job_config.clustering_fields = ["customer_id", "risk_band"]

    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()