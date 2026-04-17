def enrich(tx, cust, config):
    print("[Stage 3] Start")

    df = tx.merge(cust, on="customer_id", how="left")

    df["is_pep_transaction"] = df["pep_flag"]

    agg = df.groupby("customer_id").agg(
        txn_count=("transaction_id", "count"),
        total_amount=("amount_gbp", "sum")
    ).reset_index()

    def risk(row):
        if row["txn_count"] > config["velocity"]["txn_threshold"] or \
           row["total_amount"] > config["velocity"]["amount_threshold"]:
            return "HIGH"
        elif row["txn_count"] > 5:
            return "MEDIUM"
        return "LOW"

    agg["velocity_risk_band"] = agg.apply(risk, axis=1)

    df = df.merge(agg, on="customer_id")

    print("[Stage 3] Completed")

    return df