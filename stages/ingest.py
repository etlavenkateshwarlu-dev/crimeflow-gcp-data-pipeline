import pandas as pd
from pydantic import ValidationError
from models.transaction_model import TransactionRecord
from models.customer_model import CustomerRecord
from utils.gcs_utils import write_csv_to_gcs


def preprocess_tx(df):
    df = df.copy()

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"], dayfirst=True, errors="coerce"
    )

    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace("£", "", regex=False)
        .str.replace("Â", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    df["branch_code"] = df["branch_code"].fillna("").astype(str)

    return df


def preprocess_customer(df):
    df = df.copy()

    df["date_of_birth"] = pd.to_datetime(
        df["date_of_birth"], dayfirst=True, errors="coerce"
    )

    if "onboarded_date" in df.columns:
        df["onboarded_date"] = pd.to_datetime(
            df["onboarded_date"], dayfirst=True, errors="coerce"
        )

    df["pep_flag"] = df["pep_flag"].fillna(False).astype(bool)

    return df

def handle_duplicates(df, key_col, source):
    # Identify duplicates (keep first as valid)
    duplicate_mask = df.duplicated(subset=[key_col], keep="first")

    duplicates = df[duplicate_mask].copy()
    clean_df = df[~duplicate_mask].copy()

    # Add metadata for quarantine
    if not duplicates.empty:
        duplicates["failure_reason"] = f"DUPLICATE_{key_col.upper()}"
        duplicates["source_file"] = source

    return clean_df, duplicates

def validate_df(df, model, source):
    valid, invalid = [], []

    for _, row in df.iterrows():
        try:
            model(**row.to_dict())
            valid.append(row)
        except ValidationError as e:
            row["failure_reason"] = str(e)
            row["source_file"] = source
            invalid.append(row)

    return pd.DataFrame(valid), pd.DataFrame(invalid)


def ingest_and_validate(config):
    print("[Stage 1] Start")
    # Read raw data from GCS
    tx_df = pd.read_excel(config["storage"]["transaction_file"])
    cust_df = pd.read_json(config["storage"]["customer_file"])

    print("Preprocessing data...")
    # ===== STEP 1: Preprocess Tx and Customer Data =====
    tx_df = preprocess_tx(tx_df)
    cust_df = preprocess_customer(cust_df)

    # ===== STEP 2: VALIDATION FIRST =====
    valid_tx, invalid_tx = validate_df(tx_df, TransactionRecord, "transactions")
    valid_cust, invalid_cust = validate_df(cust_df, CustomerRecord, "customers")

     # ===== STEP 3: DUPLICATE HANDLING =====
    valid_tx, duplicate_tx = handle_duplicates(valid_tx, "transaction_id", "transactions")

    # ===== STEP 4 : COMBINE ALL FAILURES =====
    invalid_all = pd.concat([invalid_tx, invalid_cust, duplicate_tx], ignore_index=True)


    invalid_all = pd.concat([invalid_tx, invalid_cust])

    if not invalid_all.empty:
        write_csv_to_gcs(
            invalid_all,
            config["storage"]["quarantine_path"] + "invalid_records.csv"
        )

    failure_rate = len(invalid_all) / (len(tx_df) + len(cust_df))

    if failure_rate > config["quality_gate"]["max_failure_rate"]:
        raise Exception("❌ Quality Gate Triggered")

    print("[Stage 1] Completed")

    return valid_tx, valid_cust