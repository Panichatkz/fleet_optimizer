from datetime import datetime
from pymongo import MongoClient

def save_optimization_log_to_mongo(payload_input, optimization_results, total_cost):
    """Saves the complete nested JSON route solution directly into a MongoDB collection."""
    try:
        # Connects to your local running MongoDB instance
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client["dispatch_analytics"]
        collection = db["route_history"]
        
        # Construct a comprehensive document layout log
        log_document = {
            "timestamp": datetime.utcnow(),
            "total_fleet_score_cost": total_cost,
            "input_parameters": payload_input,
            "generated_itineraries": optimization_results
        }
        
        inserted_id = collection.insert_one(log_document).inserted_id
        print(f"[MongoDB Success]: Saved historical log trace under ID: {inserted_id}")
        return str(inserted_id)
    except Exception as e:
        print(f"[MongoDB Error]: Could not write document payload log to database: {e}")
        return None
