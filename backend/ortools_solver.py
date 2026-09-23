"""
OR-Tools VRP Solver
Solves Vehicle Routing Problem with constraints
"""

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


def solve_vrp(
    distance_matrix,
    num_vehicles=1,
    depot_index=0,
    time_windows=None,
    demands=None,
    vehicle_capacities=None,
    service_times=None,
    max_time=7200
):
    """
    Solve Vehicle Routing Problem using OR-Tools
    
    Args:
        distance_matrix: 2D list of distances (meters or seconds)
        num_vehicles: Number of vehicles/drivers
        depot_index: Starting location index (usually 0 = restaurant)
        time_windows: List of (earliest, latest) time for each location (seconds)
        demands: List of demand/weight for each location
        vehicle_capacities: List of capacity for each vehicle
        service_times: List of service time (seconds) at each location
        max_time: Maximum route time per vehicle (seconds)
    
    Returns:
        {
            "routes": [
                {
                    "vehicle_id": 0,
                    "stops": [0, 3, 1, 5, 0],  # indices
                    "distance": 5000,  # meters
                    "duration": 900    # seconds
                },
                ...
            ],
            "total_distance": 10000,
            "total_duration": 1800,
            "objective_value": 10000
        }
    
    Example:
        # Simple 3-stop route
        distance_matrix = [
            [0, 1000, 2000, 1500],  # From depot
            [1000, 0, 1200, 800],   # From stop 1
            [2000, 1200, 0, 1000],  # From stop 2
            [1500, 800, 1000, 0]    # From stop 3
        ]
        solution = solve_vrp(distance_matrix, num_vehicles=1, depot_index=0)
    """
    print(f"→ Solving VRP with {len(distance_matrix)} locations, {num_vehicles} vehicle(s)...")
    
    # Create routing index manager
    manager = pywrapcp.RoutingIndexManager(
        len(distance_matrix),
        num_vehicles,
        depot_index
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Create distance callback
    def distance_callback(from_index, to_index):
        """Returns the distance between the two nodes."""
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    
    # Define cost of each arc
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add capacity constraint if provided
    if demands and vehicle_capacities:
        print(f"  → Adding capacity constraints (demands: {demands}, capacities: {vehicle_capacities})")
        
        def demand_callback(from_index):
            """Returns the demand of the node."""
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            vehicle_capacities,  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
    
    # Add time window constraint if provided
    if time_windows:
        print(f"  → Adding time window constraints")
        
        routing.AddDimension(
            transit_callback_index,
            30,  # allow waiting time (30 seconds)
            max_time,  # maximum time per vehicle
            False,  # Don't force start cumul to zero
            'Time'
        )
        
        time_dimension = routing.GetDimensionOrDie('Time')
        
        # Add time window constraints for each location
        for location_idx, time_window in enumerate(time_windows):
            if location_idx == depot_index:
                continue
            index = manager.NodeToIndex(location_idx)
            time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])
        
        # Add time window for depot
        depot_idx = manager.NodeToIndex(depot_index)
        time_dimension.CumulVar(depot_idx).SetRange(0, max_time)
    
    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.seconds = 30
    
    print(f"  → Running solver (max 30 seconds)...")
    
    # Solve
    solution = routing.SolveWithParameters(search_parameters)
    
    if not solution:
        print(f"  ✗ No solution found")
        return None
    
    print(f"  ✓ Solution found! Objective value: {solution.ObjectiveValue()}")
    
    # Extract routes
    routes = []
    total_distance = 0
    total_duration = 0
    
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route = {
            "vehicle_id": vehicle_id,
            "stops": [],
            "distance": 0,
            "duration": 0
        }
        
        route_distance = 0
        
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route["stops"].append(node)
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(
                previous_index, index, vehicle_id
            )
        
        # Add final depot
        route["stops"].append(manager.IndexToNode(index))
        route["distance"] = route_distance
        route["duration"] = route_distance  # Simplified (use time matrix for accuracy)
        
        # Only add routes that have stops (not just depot -> depot)
        if len(route["stops"]) > 2:
            routes.append(route)
            total_distance += route["distance"]
            total_duration += route["duration"]
            print(f"  ✓ Vehicle {vehicle_id}: {len(route['stops'])-1} stops, {route['distance']}m")
    
    return {
        "routes": routes,
        "total_distance": total_distance,
        "total_duration": total_duration,
        "objective_value": solution.ObjectiveValue()
    }


def solve_vrp_with_time_matrix(
    distance_matrix,
    time_matrix,
    num_vehicles=1,
    depot_index=0,
    time_windows=None,
    demands=None,
    vehicle_capacities=None,
    max_time=7200
):
    """
    Solve VRP with separate distance and time matrices
    
    This is more accurate than using distance for both.
    Use distance for cost minimization, time for duration calculations.
    
    Args:
        distance_matrix: 2D list of distances (meters)
        time_matrix: 2D list of travel times (seconds)
        ... (other args same as solve_vrp)
    
    Returns:
        Same as solve_vrp, but with accurate duration calculations
    """
    print(f"→ Solving VRP with separate distance/time matrices...")
    
    manager = pywrapcp.RoutingIndexManager(
        len(distance_matrix),
        num_vehicles,
        depot_index
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    # Distance callback (for cost)
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]
    
    # Time callback (for duration)
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return time_matrix[from_node][to_node]
    
    distance_callback_index = routing.RegisterTransitCallback(distance_callback)
    time_callback_index = routing.RegisterTransitCallback(time_callback)
    
    # Use distance for cost
    routing.SetArcCostEvaluatorOfAllVehicles(distance_callback_index)
    
    # Add time dimension
    routing.AddDimension(
        time_callback_index,
        30,  # allow waiting
        max_time,
        False,
        'Time'
    )
    
    time_dimension = routing.GetDimensionOrDie('Time')
    
    # Add time windows if provided
    if time_windows:
        for location_idx, time_window in enumerate(time_windows):
            if location_idx == depot_index:
                continue
            index = manager.NodeToIndex(location_idx)
            time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])
    
    # Add capacity constraint if provided
    if demands and vehicle_capacities:
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            vehicle_capacities,
            True,
            'Capacity'
        )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.seconds = 30
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if not solution:
        return None
    
    # Extract routes with accurate time
    routes = []
    total_distance = 0
    total_duration = 0
    
    time_dimension = routing.GetDimensionOrDie('Time')
    
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route = {
            "vehicle_id": vehicle_id,
            "stops": [],
            "distance": 0,
            "duration": 0
        }
        
        route_distance = 0
        
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route["stops"].append(node)
            
            # Get time at this node
            time_var = time_dimension.CumulVar(index)
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(
                previous_index, index, vehicle_id
            )
        
        # Add final depot
        route["stops"].append(manager.IndexToNode(index))
        route["distance"] = route_distance
        
        # Get actual duration from time dimension
        final_time_var = time_dimension.CumulVar(index)
        route["duration"] = solution.Value(final_time_var)
        
        if len(route["stops"]) > 2:
            routes.append(route)
            total_distance += route["distance"]
            total_duration += route["duration"]
    
    return {
        "routes": routes,
        "total_distance": total_distance,
        "total_duration": total_duration,
        "objective_value": solution.ObjectiveValue()
    }
