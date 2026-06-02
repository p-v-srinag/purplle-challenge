import polars as pl

def calculate_conversion_funnel(pos_csv_path: str, events: list):
    """
    Correlates POS transactions with BILLING_ZONE events.
    """
    # 1. Load POS data blazingly fast with Polars
    pos_df = pl.read_csv(pos_csv_path)
    
    # 2. Extract unique visitors to the billing zone
    billing_visitors = {e.person_id for e in events if e.zone == "BILLING_ZONE"}
    
    total_store_entries = len({e.person_id for e in events if e.event_type == "ENTRY"})
    total_transactions = len(pos_df)
    
    # Calculate drop-off
    conversion_rate = (total_transactions / total_store_entries) * 100 if total_store_entries > 0 else 0
    
    return {
        "store_entries": total_store_entries,
        "billing_zone_visitors": len(billing_visitors),
        "total_transactions": total_transactions,
        "conversion_rate_percentage": round(conversion_rate, 2)
    }