from google.cloud import storage
import pandas as pd
import io

def write_csv_to_gcs(df, gcs_path):
    client = storage.Client()

    bucket_name = gcs_path.split("/")[2]
    blob_name = "/".join(gcs_path.split("/")[3:])

    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    buffer = io.StringIO()
    df.to_csv(buffer, index=False)

    blob.upload_from_string(buffer.getvalue(), content_type="text/csv")


def write_parquet_to_gcs(df, gcs_path):
    client = storage.Client()

    bucket_name = gcs_path.split("/")[2]
    blob_name = "/".join(gcs_path.split("/")[3:])

    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False)

    blob.upload_from_string(buffer.getvalue())