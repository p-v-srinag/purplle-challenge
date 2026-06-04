import polars as pl

def calculate_conversion_funnel(pos_csv_path: str, events: list):
    if not events:
        return {"status": "waiting_for_data", "metrics": {}}

    try:
        pos_df = pl.read_csv(pos_csv_path)
    except Exception:
        pos_df = pl.DataFrame({"store_id": [], "transaction_id": []})

    events_df = pl.DataFrame([vars(e) for e in events])
    
    metrics_per_store = {}
    unique_stores = events_df["store_id"].unique().to_list()

    for store in unique_stores:
        store_events = events_df.filter(pl.col("store_id") == store)
        
        store_entries = store_events.filter(pl.col("event_type") == "ENTRY")["person_id"].n_unique()
        billing_visitors = store_events.filter(pl.col("zone") == "BILLING_ZONE")["person_id"].n_unique()
        
        if "store_id" in pos_df.columns:
            store_transactions = pos_df.filter(pl.col("store_id") == store).height
        else:
            store_transactions = pos_df.height if pos_df.height > 0 else 0

        conversion_rate = (store_transactions / store_entries) * 100 if store_entries > 0 else 0

        metrics_per_store[store] = {
            "total_store_entries": store_entries,
            "billing_zone_visitors": billing_visitors,
            "total_transactions": store_transactions,
            "conversion_rate_percentage": round(conversion_rate, 2),
            "funnel_dropoff_percentage": round(100 - ((billing_visitors / store_entries) * 100) if store_entries > 0 else 0, 2)
        }

    return {
        "status": "success",
        "total_stores_tracked": len(unique_stores),
        "metrics": metrics_per_store
    }