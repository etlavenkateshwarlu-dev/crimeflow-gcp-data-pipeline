from google.cloud import bigquery

def load_dataframe(df, table_id, job_config=None):
    client = bigquery.Client()

    job = client.load_table_from_dataframe(
        df,
        table_id,
        job_config=job_config
    )
    job.result()

    print(f"Loaded {len(df)} rows to {table_id}")