# ===== NEW CODE: Data Profiling Function =====
def profile_df(df, name):
    print(f"\n📊 Profiling: {name}")
    print("Null %:\n", df.isnull().mean())
    print("Distinct:\n", df.nunique())


def enrich(tx, cust, config):

    # ===== NEW CODE: Profiling BEFORE =====
    profile_df(tx, "Before Enrich")

    # ===== NEW CODE: PEP PROPAGATION =====
    tx = tx.merge(
        cust[["customer_id", "pep_flag"]],
        on="customer_id",
        how="left"
    )

    # ===== NEW CODE: VELOCITY CALCULATION =====
    velocity_df = tx.groupby("customer_id").agg(
        txn_count=("transaction_id", "count"),
        total_amount=("amount_gbp", "sum")
    ).reset_index()

    txn_threshold = config["velocity"]["txn_threshold"]
    amount_threshold = config["velocity"]["amount_threshold"]

    velocity_df["risk_band"] = velocity_df.apply(
        lambda r: "HIGH" if r["txn_count"] > txn_threshold or r["total_amount"] > amount_threshold else "LOW",
        axis=1
    )

    # ===== NEW CODE: JOIN RISK BACK =====
    tx = tx.merge(
        velocity_df[["customer_id", "risk_band"]],
        on="customer_id",
        how="left"
    )

    # ===== NEW CODE: Profiling AFTER =====
    profile_df(tx, "After Enrich")

    return tx