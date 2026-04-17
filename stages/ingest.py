import pandas as pd
from pydantic import ValidationError
from models.transaction_model import TransactionRecord
from models.customer_model import CustomerRecord
from utils.gcs_utils import write_csv_to_gcs

def preprocess_tx(df):
    df = df.copy()

    # Fix date
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        dayfirst=True,
        errors="coerce"
    )

    # Fix amount
    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace("£", "", regex=False)
        .str.replace("Â", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Fix branch_code
    df["branch_code"] = df["branch_code"].fillna("").astype(str)

    return df


def preprocess_customer(df):
    df = df.copy()

    # Fix date_of_birth
    df["date_of_birth"] = pd.to_datetime(
        df["date_of_birth"],
        dayfirst=True,
        errors="coerce"
    )

    # Fix onboarded_date
    if "onboarded_date" in df.columns:
        df["onboarded_date"] = pd.to_datetime(
            df["onboarded_date"],
            dayfirst=True,
            errors="coerce"
        )

    # Fix pep_flag
    df["pep_flag"] = df["pep_flag"].fillna(False).astype(bool)

    return df

def validate_df(df, model, source):
    valid, invalid = [], []

    for index, row in df.iterrows():
        try:
            model(**row.to_dict())
            valid.append(row)
        except ValidationError as e:
            print(e)
            row["failure_reason"] = str(e)
            row["source_file"] = source
            invalid.append(row)

    return pd.DataFrame(valid), pd.DataFrame(invalid)




def ingest_and_validate(config):
    print("[Stage 1] Start")

   # ✅ Step 1: Read data
    tx_df = pd.read_excel(config["storage"]["transaction_file"])
    cust_df = pd.read_json(config["storage"]["customer_file"])
    
    print("Preprocessing data...")

    tx_df = preprocess_tx(tx_df)
    cust_df = preprocess_customer(cust_df)

    valid_tx, invalid_tx = validate_df(tx_df, TransactionRecord, "transactions")
    print(f"valid_tx :{valid_tx}")
    print(f"invalid_tx:{invalid_tx}")
    valid_cust, invalid_cust = validate_df(cust_df, CustomerRecord, "customers")

    invalid_all = pd.concat([invalid_tx, invalid_cust])

    #  WRITE TO GCS QUARANTINE USING UTILS
    if not invalid_all.empty:
        write_csv_to_gcs(
            invalid_all,
            config["storage"]["quarantine_path"] + "invalid_records.csv"
        )

    failure_rate = len(invalid_all) / (len(tx_df) + len(cust_df))

    if failure_rate > config["quality_gate"]["max_failure_rate"]:
        raise Exception("❌ Quality Gate Triggered")

    print(f"[Stage 1] Completed: {len(valid_tx)} valid, {len(invalid_all)} invalid")

    return valid_tx, valid_cust