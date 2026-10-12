from bson import ObjectId
from datetime import datetime, timedelta
from pymongo import MongoClient

def query_historical_manifests(target_date_str: str):
    """
    Queries past optimization logs by date string (YYYY-MM-DD).
    Aggregates financial KPIs directly from the raw database layers.
    """
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client["dispatch_analytics"]
        collection = db["route_history"]
        
        # Parse query string into datetime range boundaries
        start_date = datetime.strptime(target_date_str, "%Y-%m-%d")
        end_date = start_date + timedelta(days=1)
        
        query = {"timestamp": {"$gte": start_date, "$lt": end_date}}
        cursor = collection.find(query)
        
        records = []
        summary_stats = {
            "total_runs_processed": 0,
            "total_fleet_distance_km": 0.0,
            "total_fuel_burn_liters": 0.0,
            "accumulated_operating_costs": 0.0,
            "total_money_saved_roi": 0.0
        }
        
        for doc in cursor:
            summary_stats["total_runs_processed"] += 1
            # Check if document contains our updated financial schema metrics
            if "financial_roi_analysis" in doc or "fleet_logistics_summary" in doc:
                # Use default fallback values to catch older mock format snapshots safely
                log_data = doc.get("fleet_logistics_summary", {})
                roi_data = doc.get("financial_roi_analysis", {})
                
                summary_stats["total_fleet_distance_km"] += log_data.get("total_distance_processed_km", 0.0)
                summary_stats["total_fuel_burn_liters"] += log_data.get("fuel_usage_liters", 0.0)
                summary_stats["accumulated_operating_costs"] += roi_data.get("total_operating_cost", 0.0)
                summary_stats["total_money_saved_roi"] += roi_data.get("projected_daily_savings_roi", 0.0)
            
            records.append({
                "log_id": str(doc["_id"]),
                "timestamp": doc["timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
                "results": doc["generated_itineraries"]
            })
            
        # Standardize decimal output formats for readability
        for key in summary_stats:
            if isinstance(summary_stats[key], float):
                summary_stats[key] = round(summary_stats[key], 2)
                
        return {"summary_dashboard_kpis": summary_stats, "individual_runs": records}
    except Exception as e:
        print(f"[Analytics Fault]: {e}")
        return {"error": "Could not connect to document database layer."}
