@app.get("/dashboard", response_class=HTMLResponse)
async def get_executive_dashboard(
    request: Request, 
    base_id: str = Query(None), 
    compare_id: str = Query(None)
):
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = client["dispatch_analytics"]
    collection = db["route_history"]
    all_docs = list(collection.find({}, {"_id": 1, "timestamp": 1, "total_fleet_score_cost": 1}).sort("timestamp", -1))
    
    if not all_docs: 
        return HTMLResponse(content="<div style='font-family:sans-serif;text-align:center;padding:100px;'><h2>🔒 Executive Dashboard Locked</h2><p>Upload a spreadsheet on Swagger first.</p></div>", status_code=200)
        
    dr_list = [{"id": str(d["_id"]), "date": d["timestamp"].strftime("%Y-%m-%d %H:%M"), "cost": round(d.get("total_fleet_score_cost", 0.0), 1)} for d in all_docs]
    
    # Fallback to latest run if IDs are invalid or missing
    valid_ids = [d["id"] for d in dr_list]
    active_base_id = base_id if base_id in valid_ids else dr_list[0]["id"]
    active_compare_id = compare_id if compare_id in valid_ids else (dr_list[1]["id"] if len(dr_list) > 1 else dr_list[0]["id"])
    
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "all_runs": dr_list, 
            "base_id": active_base_id, 
            "compare_id": active_compare_id, 
            "data_a": extract_profile_data(active_base_id, collection), 
            "data_b": extract_profile_data(active_compare_id, collection)
        }
    )