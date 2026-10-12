import random
import math
import numpy as np

class AdvancedFleetOptimizer:
    def __init__(self, vehicles, initial_temp=1000.0, cooling_rate=0.995, max_iterations=2000):
        """
        vehicles: list of dicts with 'vehicle_id', 'driver_name', 'registration', 'max_capacity'
        """
        self.vehicles = vehicles
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate
        self.max_iterations = max_iterations

    def solve(self, road_matrix, locations):
        """
        Solves the multi-vehicle routing problem with time windows using Simulated Annealing.
        Returns: (optimal_routes, final_cost_score)
        """
        num_locations = len(locations)
        if num_locations <= 1:
            return [[] for _ in self.vehicles], 0.0

        # Customer nodes exclude the depot (index 0)
        customer_nodes = list(range(1, num_locations))
        num_vehicles = len(self.vehicles)

        if not customer_nodes or num_vehicles == 0:
            return [[] for _ in self.vehicles], 0.0

        # 1. Generate Initial Feasible/Greedy Solution across available vehicles
        current_solution = self._generate_initial_solution(customer_nodes, num_vehicles, road_matrix, locations)
        current_score = self._evaluate_solution(current_solution, road_matrix, locations)

        best_solution = [list(route) for route in current_solution]
        best_score = current_score

        temp = self.initial_temp

        # 2. Annealing Loop
        for _ in range(self.max_iterations):
            temp *= self.cooling_rate
            if temp < 1e-3:
                break

            # Mutate current solution using neighborhood operators
            neighbor_solution = self._get_neighbor(current_solution, customer_nodes)
            neighbor_score = self._evaluate_solution(neighbor_solution, road_matrix, locations)

            # Calculate cost delta
            delta = neighbor_score - current_score

            # Accept better solutions always, worse solutions conditionally based on temperature
            if delta < 0 or random.random() < math.exp(-delta / temp):
                current_solution = [list(route) for route in neighbor_solution]
                current_score = neighbor_score

                if current_score < best_score:
                    best_solution = [list(route) for route in current_solution]
                    best_score = current_score

        return best_solution, best_score

    def _generate_initial_solution(self, customer_nodes, num_vehicles, road_matrix, locations):
        """Splits customer nodes roughly among available vehicles while respecting capacities."""
        random.shuffle(customer_nodes)
        routes = [[] for _ in range(num_vehicles)]
        
        v_caps = [v.get("max_capacity", 1000.0) for v in self.vehicles]
        current_v = 0
        current_load = 0.0

        for node in customer_nodes:
            demand = locations[node].demand_weight
            # Check capacity or switch truck
            if current_load + demand > v_caps[current_v] and current_v < num_vehicles - 1:
                current_v += 1
                current_load = 0.0
            routes[current_v].append(node)
            current_load += demand

        return routes

    def _get_neighbor(self, solution, customer_nodes):
        """Applies random neighborhood perturbation: swap, shift, or 2-opt intra-route."""
        new_solution = [list(route) for route in solution]
        non_empty_routes = [i for i, r in enumerate(new_solution) if len(r) > 0]

        if not non_empty_routes:
            return new_solution

        choice = random.random()
        if choice < 0.4 and len(non_empty_routes) >= 1:
            # Shift a node from one route to another (or same)
            src_idx = random.choice(non_empty_routes)
            if len(new_solution[src_idx]) > 0:
                node = new_solution[src_idx].pop(random.randrange(len(new_solution[src_idx])))
                dest_idx = random.randrange(len(new_solution))
                new_solution[dest_idx].insert(random.randrange(len(new_solution[dest_idx]) + 1), node)

        elif choice < 0.8 and len(non_empty_routes) >= 1:
            # 2-opt swap within a route to untangle paths
            r_idx = random.choice(non_empty_routes)
            route = new_solution[r_idx]
            if len(route) >= 3:
                i, j = sorted(random.sample(range(len(route)), 2))
                new_solution[r_idx][i:j+1] = reversed(route[i:j+1])

        else:
            # Swap two random customer nodes
            all_assigned = [(r_idx, n_idx) for r_idx, r in enumerate(new_solution) for n_idx in range(len(r))]
            if len(all_assigned) >= 2:
                (r1, n1), (r2, n2) = random.sample(all_assigned, 2)
                new_solution[r1][n1], new_solution[r2][n2] = new_solution[r2][n2], new_solution[r1][n1]

        return new_solution

    def _evaluate_solution(self, solution, road_matrix, locations):
        """Computes total cost objective including distance, time window penalties, and capacity penalties."""
        total_distance = 0.0
        penalty = 0.0
        v_caps = [v.get("max_capacity", 1000.0) for v in self.vehicles]

        for v_idx, route in enumerate(solution):
            if not route:
                continue

            current_load = sum(locations[node].demand_weight for node in route)
            if v_idx < len(v_caps) and current_load > v_caps[v_idx]:
                penalty += (current_load - v_caps[v_idx]) * 50.0  # Heavy weight penalty

            # Distance tracking from depot (0) -> route -> depot (0)
            prev_node = 0
            current_time = 480.0  # DEPOT_START_TIME = 480 mins (8:00 AM)

            for node in route:
                dist = road_matrix[prev_node][node]
                total_distance += dist

                # Speed calculation based on traffic status
                spd = 15.0 if locations[node].traffic_status == "heavy traffic" else 60.0
                travel_time = (dist / spd) * 60.0
                current_time += travel_time

                # Time window constraint check
                if current_time > locations[node].window_end:
                    lateness = current_time - locations[node].window_end
                    penalty += lateness * 25.0  # Heavy time window breach penalty

                current_time += 30.0  # MAX_OFF_LOAD_TIME
                prev_node = node

            # Return journey to depot
            total_distance += road_matrix[prev_node][0]

        # Final objective score: distance cost + penalty cost
        return total_distance + penalty