import pandas as pd
from utils.gcs_utils import write_parquet_to_gcs

def cleanse(tx, cust, config):
    print("[Stage 2] Start")

    tx = tx.copy()
    cust = cust.copy()

    # TRANSACTIONS
    tx = tx.drop_duplicates("transaction_id")

    tx["amount"] = (
        tx["amount"].astype(str)
        .str.replace("£", "", regex=False)
        .str.replace(",", "", regex=False)
    )

    tx["amount"] = pd.to_numeric(tx["amount"], errors="coerce")
    tx["is_refund"] = tx["amount"] < 0
    tx["amount_gbp"] = tx["amount"].abs()

    tx["transaction_date"] = pd.to_datetime(
        tx["transaction_date"], dayfirst=True, errors="coerce"
    )

    tx["currency_unit"] = tx["currency_unit"].str.upper().replace(
        {"£": "GBP", "POUNDS STERLING": "GBP"}
    )

    tx["channel"] = tx["channel"].str.strip().str.upper()

    # CUSTOMERS
    cust = cust.sort_values("onboarded_date").drop_duplicates("customer_id", keep="last")

    cust["pep_flag"] = cust["pep_flag"].fillna(False)
    cust["risk_rating"] = cust["risk_rating"].str.title().replace({"H": "High"})
    cust["risk_rating"] = cust["risk_rating"].fillna("Medium")

    cust["country_code"] = cust["country_code"].str.upper()

    cust["date_of_birth"] = pd.to_datetime(
        cust["date_of_birth"], dayfirst=True, errors="coerce"
    )

    # WRITE TO GCS
    write_parquet_to_gcs(
        tx,
        config["storage"]["cleansed_path"] + "cleansed_transactions.parquet"
    )

    write_parquet_to_gcs(
        cust,
        config["storage"]["cleansed_path"] + "cleansed_customers.parquet"
    )

    print("[Stage 2] Completed")

    return tx, cust