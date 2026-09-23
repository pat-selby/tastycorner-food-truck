"""
Google Routes API Integration
Handles computeRouteMatrix calls with caching
"""

import requests
import hashlib
import json
import os
import math
import random
from datetime import datetime, timedelta

ROUTE_CACHE_FILE = 'data/route_cache.json'

# EMERGENCY COST CONTROL: Set to True to disable all live Google API calls
USE_MOCK_DATA = True

def load_route_cache():
    """Load cached route matrices"""
    if os.path.exists(ROUTE_CACHE_FILE):
        try:
            with open(ROUTE_CACHE_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_route_cache(cache):
    """Save route cache"""
    os.makedirs('data', exist_ok=True)
    with open(ROUTE_CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)

def get_cache_key(origins, destinations):
    """Generate cache key from origins/destinations"""
    data = json.dumps({'origins': origins, 'destinations': destinations}, sort_keys=True)
    return hashlib.md5(data.encode()).hexdigest()

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate approximate distance in meters between two points"""
    R = 6371000  # Earth radius in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def compute_route_matrix(origins, destinations, api_key, use_cache=True):
    """
    Call Google Routes API computeRouteMatrix
    
    Args:
        origins: List of {"latitude": lat, "longitude": lng}
        destinations: List of {"latitude": lat, "longitude": lng}
        api_key: Google Maps API key
        use_cache: Whether to use cached results (default True)
    
    Returns:
        {
            "distances": [[dist_0_0, dist_0_1, ...], ...],  # meters
            "durations": [[dur_0_0, dur_0_1, ...], ...]     # seconds
        }
    """
    if USE_MOCK_DATA:
        print(f"⚠ MOCK DATA MODE: Generating synthetic route matrix for {len(origins)}x{len(destinations)}")
        num_origins = len(origins)
        num_destinations = len(destinations)
        
        distances = [[0] * num_destinations for _ in range(num_origins)]
        durations = [[0] * num_destinations for _ in range(num_origins)]
        
        for i, origin in enumerate(origins):
            for j, dest in enumerate(destinations):
                # Calculate straight-line distance
                dist_meters = haversine_distance(
                    origin['latitude'], origin['longitude'],
                    dest['latitude'], dest['longitude']
                )
                # Add 30% for road network inefficiency
                road_dist = dist_meters * 1.3
                
                # Assume average speed of 30 km/h (8.33 m/s) for city driving
                duration_sec = road_dist / 8.33
                
                distances[i][j] = int(road_dist)
                durations[i][j] = int(duration_sec)
        
        return {
            "distances": distances,
            "durations": durations
        }

    # Check cache first
    if use_cache:
        cache = load_route_cache()
        cache_key = get_cache_key(origins, destinations)
        
        if cache_key in cache:
            cached = cache[cache_key]
            expires_at = datetime.fromisoformat(cached['expires_at'])
            if datetime.now() < expires_at:
                print(f"✓ Using cached route matrix (key: {cache_key[:8]}...)")
                return cached['matrix']
    
    print(f"→ Calling Google Routes API for {len(origins)}x{len(destinations)} matrix...")
    
    # Call Google Routes API
    url = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "originIndex,destinationIndex,duration,distanceMeters,status"
    }
    
    payload = {
        "origins": [
            {"waypoint": {"location": {"latLng": o}}} 
            for o in origins
        ],
        "destinations": [
            {"waypoint": {"location": {"latLng": d}}} 
            for d in destinations
        ],
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code != 200:
        raise Exception(f"Google Routes API error: {response.status_code} - {response.text}")
    
    data = response.json()
    
    # Parse response into matrix format
    num_origins = len(origins)
    num_destinations = len(destinations)
    
    distances = [[0] * num_destinations for _ in range(num_origins)]
    durations = [[0] * num_destinations for _ in range(num_origins)]
    
    for element in data:
        origin_idx = element['originIndex']
        dest_idx = element['destinationIndex']
        
        if element['status'] == 'OK':
            # Duration is like "120s"
            duration_str = element['duration']
            duration_seconds = int(duration_str.rstrip('s'))
            
            distances[origin_idx][dest_idx] = element['distanceMeters']
            durations[origin_idx][dest_idx] = duration_seconds
        else:
            # Use large value for unreachable
            distances[origin_idx][dest_idx] = 999999
            durations[origin_idx][dest_idx] = 999999
    
    result = {
        "distances": distances,
        "durations": durations
    }
    
    print(f"✓ Received matrix from Google Routes API")
    
    # Cache the result (1 hour expiration)
    if use_cache:
        cache = load_route_cache()
        cache_key = get_cache_key(origins, destinations)
        cache[cache_key] = {
            "origins": origins,
            "destinations": destinations,
            "matrix": result,
            "created_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(hours=1)).isoformat()
        }
        save_route_cache(cache)
        print(f"✓ Cached matrix for 1 hour")
    
    return result


def compute_route(origin, destination, waypoints, api_key):
    """
    Call Google Routes API computeRoutes with waypoint optimization
    
    Args:
        origin: {"latitude": lat, "longitude": lng}
        destination: {"latitude": lat, "longitude": lng}
        waypoints: List of {"latitude": lat, "longitude": lng}
        api_key: Google Maps API key
    
    Returns:
        {
            "polyline": "encoded_polyline_string",
            "distance_meters": 5000,
            "duration_seconds": 900,
            "optimized_waypoint_order": [0, 2, 1]  # if optimization enabled
        }
    """
    if USE_MOCK_DATA:
        print(f"⚠ MOCK DATA MODE: Generating synthetic route for {len(waypoints)} waypoints")
        
        # Calculate total distance via waypoints (simple order)
        total_dist = 0
        current = origin
        
        # Simple mock optimization: just keep original order
        optimized_order = list(range(len(waypoints)))
        
        # Calculate distance
        points = [origin] + [waypoints[i] for i in optimized_order] + [destination]
        for i in range(len(points) - 1):
            total_dist += haversine_distance(
                points[i]['latitude'], points[i]['longitude'],
                points[i+1]['latitude'], points[i+1]['longitude']
            )
            
        road_dist = total_dist * 1.3
        duration_sec = road_dist / 8.33
        
        return {
            "polyline": "", # No polyline for mock
            "distance_meters": int(road_dist),
            "duration_seconds": int(duration_sec),
            "optimized_waypoint_order": optimized_order
        }

    url = "https://routes.googleapis.com/directions/v2:computeRoutes"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "routes.duration,routes.distanceMeters,routes.polyline.encodedPolyline,routes.optimizedIntermediateWaypointIndex"
    }
    
    payload = {
        "origin": {"location": {"latLng": origin}},
        "destination": {"location": {"latLng": destination}},
        "intermediates": [
            {"location": {"latLng": wp}} for wp in waypoints
        ],
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE",
        "optimizeWaypointOrder": True
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code != 200:
        raise Exception(f"Google Routes API error: {response.status_code} - {response.text}")
    
    data = response.json()
    
    if 'routes' not in data or len(data['routes']) == 0:
        raise Exception("No routes found")
    
    route = data['routes'][0]
    
    return {
        "polyline": route['polyline']['encodedPolyline'],
        "distance_meters": route['distanceMeters'],
        "duration_seconds": int(route['duration'].rstrip('s')),
        "optimized_waypoint_order": route.get('optimizedIntermediateWaypointIndex', [])
    }
