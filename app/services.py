import folium
import os

class FleetMapVisualizer:
    """Generates localized interactive maps with distinct route overlays per vehicle."""
    @staticmethod
    def generate_daily_map(resolved_locations, fleet_routes, output_dir="maps_cache"):
        """
        Processes coordinate matrices and writes out a standalone HTML map file.
        Returns the absolute filepath string of the generated dashboard.
        """
        # Ensure our maps cache directory exists
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # Center map dynamically around your starting Distribution Depot (Index 0)
        depot = resolved_locations[0]
        m = folium.Map(location=[depot.latitude, depot.longitude], zoom_start=13, tiles="OpenStreetMap")
        
        # High-visibility color tracking matrix for distinct vehicle routes
        route_colors = ["#FF5733", "#2ECC71", "#3498DB", "#9B59B6", "#F1C40F"]
        
        # 1. Overlay operational vehicle paths
        for v_idx, route in enumerate(fleet_routes):
            if not route:
                continue
            color = route_colors[v_idx % len(route_colors)]
            
            # Formulate spatial coordinate lines starting and ending at Depot
            points = [[depot.latitude, depot.longitude]]
            for node in route:
                points.append([resolved_locations[node].latitude, resolved_locations[node].longitude])
            points.append([depot.latitude, depot.longitude])
            
            folium.PolyLine(
                locations=points, 
                color=color, 
                weight=5, 
                opacity=0.85, 
                tooltip=f"Driver Fleet Van #{v_idx + 1} Itinerary Track"
            ).add_to(m)
            
        # 2. Drop interactive delivery marker pins onto the map
        for idx, loc in enumerate(resolved_locations):
            if idx == 0:
                folium.Marker(
                    [loc.latitude, loc.longitude], 
                    popup="<b>MAIN DISTRIBUTION DEPOT HUB</b>", 
                    icon=folium.Icon(color="red", icon="home")
                ).add_to(m)
            else:
                popup_text = f"<b>Stop Name: {loc.name}</b><br>Payload Weight: {loc.demand_weight}kg"
                folium.Marker(
                    [loc.latitude, loc.longitude], 
                    popup=popup_text, 
                    icon=folium.Icon(color="blue", icon="shopping-cart")
                ).add_to(m)
                
        file_path = os.path.join(output_dir, "latest_dispatch_map.html")
        m.save(file_path)
        return file_path
