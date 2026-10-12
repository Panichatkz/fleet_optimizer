import os
import math
import folium

class FleetMapVisualizer:
    """
    Generates customized OpenStreetMap dashboards with route overlays,
    predictive ETA tracking markers, and real-time financial KPI cards.
    """

    @staticmethod
    def generate_daily_map(payload_locations, dispatched_manifests, undelivered_manifest, output_dir="maps_cache"):
        # Create output maps directory if it does not exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # FIXED FIXED PERMANENTLY: Extract the first item (Index 0) from the payload list array
        depot = payload_locations[0]
        
        # Initialize folium leaf map centered on the single isolated Depot object coordinates
        m = folium.Map(location=[depot.latitude, depot.longitude], zoom_start=11, tiles="OpenStreetMap")
        
        # High-contrast hex codes for individual driver trail segregation
        route_colors = ["#3498DB", "#2ECC71", "#9B59B6", "#F1C40F", "#E67E22"]
        
        total_km = 0.0
        driver_allocations_html = ""
        
        # Overlay clear highway routes and compute downstream arrival times
        for v_idx, manifest in enumerate(dispatched_manifests):
            color = route_colors[v_idx % len(route_colors)]
            points = [[depot.latitude, depot.longitude]]
            
            for stop in manifest["itinerary_stops"]:
                node_obj = payload_locations[stop["node_index"]]
                points.append([node_obj.latitude, node_obj.longitude])
                
                # Check localized road bottleneck constraints for map marker styling
                if stop["road_condition"] == "HEAVY TRAFFIC":
                    pin_color = "orange"
                    icon_shape = "warning-sign"
                    status_lbl = "<b style='color:#E67E22;'>⚠️ CONGESTED TRANSIT CRAWL</b>"
                else:
                    pin_color = "green"
                    icon_shape = "ok-sign"
                    status_lbl = "<b style='color:#27AE60;'>✅ CLEAR HIGHWAY</b>"
                    
                popup_lbl = f"""
                <div style="font-family:'Segoe UI',sans-serif; font-size:12px; width:220px;">
                    {status_lbl}<br><br>
                    <b>Stop Name:</b> {stop['name']}<br>
                    ⏱️ <b>Predicted ETA:</b> {stop['arrival_eta']} AM/PM<br>
                    📦 <b>Offloaded Cargo:</b> {stop['cargo_dropped_kg']} KG
                </div>
                """
                
                folium.Marker(
                    location=[node_obj.latitude, node_obj.longitude],
                    popup=folium.Popup(popup_lbl, max_width=250),
                    icon=folium.Icon(color=pin_color, icon=icon_shape)
                ).add_to(m)
                
            # Close vehicle path track by routing back to warehouse depot
            points.append([depot.latitude, depot.longitude])
            total_km += manifest["route_distance_km"]
            
            # Format the vehicle fleet allocation breakdown block
            driver_allocations_html += f"""
            <div style="margin-bottom:8px; font-size:12px; padding:6px 10px; border-left:4px solid {color}; background-color:#F8F9F9; border-radius:0 4px 4px 0;">
                👤 <strong>{manifest['assigned_driver']}</strong> (Truck: {manifest['assigned_truck_registration']})<br>
                <span style='color:#7F8C8D; font-size:11px;'>Returns to Depot at: <b>{manifest['depot_return_eta']}</b></span>
            </div>
            """
            
            folium.PolyLine(locations=points, color=color, weight=5, opacity=0.85).add_to(m)

        # Flag undelivered cargo items as red alert markers
        for skipped in undelivered_manifest:
            for loc in payload_locations:
                if loc.name == skipped["customer_name"]:
                    popup_lbl = f"""
                    <div style="font-family:'Segoe UI',sans-serif; font-size:12px; width:240px;">
                        <b style="color:#C0392B; font-size:13px;">⚠️ TRAFFIC RE-ROUTE DROP</b><br><br>
                        🏢 <b>Customer:</b> {loc.name}<br>
                        📦 <b>Weight Left:</b> {skipped['weight_kg']} KG<br>
                        🛑 <b>Reason:</b> {skipped['reason_code']}
                    </div>
                    """
                    folium.Marker(
                        location=[loc.latitude, loc.longitude],
                        popup=folium.Popup(popup_lbl, max_width=260),
                        icon=folium.Icon(color="red", icon="remove-sign")
                    ).add_to(m)

        # Draw primary central distribution center landmark pin
        folium.Marker(
            location=[depot.latitude, depot.longitude], 
            popup="<b>MAIN CENTRAL STORAGE HUB BASE</b>", 
            icon=folium.Icon(color="darkblue", icon="home")
        ).add_to(m)

        # Generate financial KES telemetry analysis parameters
        fuel_liters = (total_km / 100.0) * 12.0
        fuel_cost = fuel_liters * 175.50
        labor_cost = (total_km / 60.0) * 450.00 
        net_operating_cost = fuel_cost + labor_cost
        saved_roi = net_operating_cost * 0.35
        skipped_count = len(undelivered_manifest)

        # Adapt scorecard alert styling dynamically based on missing inventory drops
        if skipped_count > 0:
            alert_style = "background-color:#FADBD8; border:1px solid #F5B7B1; color:#78281F;"
            alert_label = f"⚠️ {skipped_count} STOPS REMOVED VIA HIGHWAY DELAYS"
        else:
            alert_style = "background-color:#E8F8F5; border:1px solid #A3E4D7; color:#117A65;"
            alert_label = "✅ ALL HIGHWAYS CLEAR - 100% DISPATCH OPERATIONAL"

        # Construct final non-techie layout display card container
        scorecard_html = f"""
        <div style="
            position: fixed; bottom: 30px; left: 30px; width: 360px; z-index:9999; 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: rgba(255, 255, 255, 0.96); padding: 20px; border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15); border: 1px solid #E0E0E0;
            ">
            <h4 style="margin-top:0; color:#2C3E50; border-bottom: 2px solid #3498DB; padding-bottom:8px; font-size:15px; margin-bottom:10px;">
                🚛 Active Fleet Driver Dispatch List
            </h4>
            
            {driver_allocations_html}
            
            <div style="{alert_style} padding:8px; border-radius:6px; text-align:center; font-size:11px; font-weight:bold; margin-top:12px; margin-bottom:12px; text-transform:uppercase; letter-spacing:0.5px;">
                {alert_label}
            </div>

            <h4 style="margin-top:15px; color:#2C3E50; border-bottom: 2px solid #2ECC71; padding-bottom:8px; font-size:15px; margin-bottom:10px;">
                📊 Daily Performance Summary
            </h4>
            <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:13px;">
                <span style="color:#7F8C8D;">Total Fleet Distance:</span><strong>{total_km:.1f} KM</strong>
            </div>
            <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:13px;">
                <span style="color:#7F8C8D;">Fuel Consumption:</span><strong>⛽ {fuel_liters:.1f} Liters</strong>
            </div>
            <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:13px;">
                <span style="color:#7F8C8D;">Active Duty Labor:</span><strong>⏱️ {total_km/60.0:.1f} Hours</strong>
            </div>
            
            <hr style="border:0; border-top:1px solid #EEF2F3; margin:12px 0;">
            
            <div style="display:flex; justify-content:space-between; margin-bottom:12px; font-size:13px;">
                <span style="color:#2C3E50; font-weight:bold;">Net Fleet Running Cost:</span>
                <span style="color:#C0392B; font-weight:bold;">KES {net_operating_cost:,.2f}</span>
            </div>
            
            <div style="background-color:#E8F8F5; padding:12px; border-radius:8px; text-align:center; border:1px solid #A3E4D7; margin-top:5px;">
                <span style="color:#16A085; font-size:11px; font-weight:bold; display:block; text-transform:uppercase; letter-spacing:0.5px;">💰 Local Financial ROI Savings</span>
                <strong style="color:#117A65; font-size:20px; display:block; margin-top:4px;">KES {saved_roi:,.2f} Saved Today</strong>
            </div>
        </div>
        """
        
        # Inject HTML scorecard and compile independent map asset file
        m.get_root().html.add_child(folium.Element(scorecard_html))
        file_path = os.path.join(output_dir, "latest_dispatch_map.html")
        m.save(file_path)
        return file_path
