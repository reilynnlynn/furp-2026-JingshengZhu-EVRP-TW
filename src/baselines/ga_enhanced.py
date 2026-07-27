"""
Enhanced GA for EVRP-TW.

Main differences from ga_baseline:
    1. Feasibility-aware penalty fitness.
    2. Feasibility-aware best solution selection.
    3. Simple EV battery repair by inserting charging stations.
    4. Time-window-oriented initialization.
    5. Greedy route splitting with capacity and battery awareness.

The solver keeps the same public interface expected by the experiment scripts:

    solve_ga_enhanced(instance, seed=None, population_size=80, generations=80)

The returned object is a Solution with routes, where each route is represented
as a sequence of node ids.
"""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from src.instance import EVRPTWInstance, Node
from src.solution import Route, Solution
from src.checker import check_solution


@dataclass
class EnhancedGAResult:
    solution: Solution
    feasible: bool
    objective: float
    runtime: float
    messages: List[str]
    generations: int
    population_size: int
    seed: Optional[int]


def _get_node(instance: EVRPTWInstance, node_id: int) -> Node:
    if hasattr(instance, "get_node"):
        return instance.get_node(node_id)
    for node in getattr(instance, "nodes", []):
        if getattr(node, "id", None) == node_id:
            return node
    raise ValueError(f"Node with id {node_id} not found.")


def _node_id(node_or_id: Any) -> int:
    return int(getattr(node_or_id, "id", node_or_id))


def _depot_id(instance: EVRPTWInstance) -> int:
    depot = getattr(instance, "depot", None)
    if depot is not None:
        return _node_id(depot)

    nodes = getattr(instance, "nodes", [])
    for node in nodes:
        if getattr(node, "node_type", None) == "depot":
            return int(getattr(node, "id"))

    return 0


def _customer_ids(instance: EVRPTWInstance) -> List[int]:
    customers = getattr(instance, "customers", None)
    if customers is not None:
        return [_node_id(c) for c in customers]

    result = []
    for node in getattr(instance, "nodes", []):
        if getattr(node, "node_type", None) == "customer":
            result.append(int(getattr(node, "id")))
    return result


def _station_ids(instance: EVRPTWInstance) -> List[int]:
    stations = getattr(instance, "stations", None)
    if stations is not None:
        return [_node_id(s) for s in stations]

    stations = getattr(instance, "charging_stations", None)
    if stations is not None:
        return [_node_id(s) for s in stations]

    result = []
    for node in getattr(instance, "nodes", []):
        if getattr(node, "node_type", None) == "station":
            result.append(int(getattr(node, "id")))
    return result


def _euclidean_distance(a: Node, b: Node) -> float:
    ax = float(getattr(a, "x", 0.0))
    ay = float(getattr(a, "y", 0.0))
    bx = float(getattr(b, "x", 0.0))
    by = float(getattr(b, "y", 0.0))
    return math.hypot(ax - bx, ay - by)


def _distance(instance: EVRPTWInstance, from_id: int, to_id: int) -> float:
    if from_id == to_id:
        return 0.0

    if hasattr(instance, "distance"):
        try:
            return float(instance.distance(from_id, to_id))
        except Exception:
            pass

    if hasattr(instance, "distance_matrix"):
        try:
            return float(instance.distance_matrix[from_id][to_id])
        except Exception:
            pass

    return _euclidean_distance(_get_node(instance, from_id), _get_node(instance, to_id))


def _route_node_ids(route: Route) -> List[int]:
    if hasattr(route, "node_ids"):
        return list(getattr(route, "node_ids"))
    if hasattr(route, "node_sequence"):
        return list(getattr(route, "node_sequence"))
    if hasattr(route, "nodes"):
        return [_node_id(n) for n in getattr(route, "nodes")]
    return []


def _make_route(node_ids: List[int]) -> Route:
    try:
        return Route(node_ids=node_ids)
    except TypeError:
        try:
            return Route(node_sequence=node_ids)
        except TypeError:
            route = Route()
            if hasattr(route, "node_ids"):
                route.node_ids = node_ids
            elif hasattr(route, "node_sequence"):
                route.node_sequence = node_ids
            else:
                setattr(route, "node_ids", node_ids)
            return route


def _make_solution(routes: List[Route]) -> Solution:
    try:
        return Solution(routes=routes)
    except TypeError:
        solution = Solution()
        solution.routes = routes
        return solution


def _solution_distance(instance: EVRPTWInstance, solution: Solution) -> float:
    total = 0.0
    for route in getattr(solution, "routes", []):
        ids = _route_node_ids(route)
        for i in range(len(ids) - 1):
            total += _distance(instance, ids[i], ids[i + 1])
    return total


def _safe_check(instance: EVRPTWInstance, solution: Solution) -> Tuple[bool, List[str]]:
    try:
        result = check_solution(instance, solution)
    except Exception as exc:
        return False, [f"checker_exception: {exc}"]

    feasible = bool(getattr(result, "feasible", False))
    messages = getattr(result, "messages", [])
    if messages is None:
        messages = []
    return feasible, list(messages)


def _message_count(messages: Sequence[str], keyword: str) -> int:
    keyword = keyword.lower()
    return sum(1 for msg in messages if keyword in str(msg).lower())


class GAEnhanced:
    def __init__(
        self,
        instance: EVRPTWInstance,
        seed: Optional[int] = None,
        population_size: int = 80,
        generations: int = 80,
    ) -> None:
        self.instance = instance
        self.seed = seed
        self.random = random.Random(seed)
        self.population_size = int(population_size)
        self.generations = int(generations)

        self.depot_id = _depot_id(instance)
        self.customer_ids = _customer_ids(instance)
        self.station_ids = _station_ids(instance)

        self.vehicle_capacity = float(
            getattr(instance, "vehicle_capacity", getattr(instance, "capacity", 10**9))
        )
        self.battery_capacity = float(
            getattr(
                instance,
                "battery_capacity",
                getattr(instance, "battery", getattr(instance, "max_battery", 10**9)),
            )
        )
        self.energy_consumption_rate = float(
            getattr(
                instance,
                "energy_consumption_rate",
                getattr(instance, "consumption_rate", getattr(instance, "energy_rate", 1.0)),
            )
        )

    def solve(self) -> EnhancedGAResult:
        start_time = time.perf_counter()

        if not self.customer_ids:
            solution = _make_solution([])
            feasible, messages = _safe_check(self.instance, solution)
            runtime = time.perf_counter() - start_time
            return EnhancedGAResult(
                solution=solution,
                feasible=feasible,
                objective=0.0,
                runtime=runtime,
                messages=messages,
                generations=self.generations,
                population_size=self.population_size,
                seed=self.seed,
            )

        population = self._initialize_population()
        best_chromosome: Optional[List[int]] = None
        best_solution: Optional[Solution] = None
        best_score = float("inf")
        best_feasible = False
        best_messages: List[str] = []

        for _ in range(self.generations):
            evaluated = []
            for chromosome in population:
                solution = self._decode(chromosome)
                feasible, messages = _safe_check(self.instance, solution)
                score = self._fitness(solution, feasible, messages)
                evaluated.append((score, feasible, chromosome, solution, messages))

                if self._is_better(score, feasible, best_score, best_feasible):
                    best_score = score
                    best_feasible = feasible
                    best_chromosome = list(chromosome)
                    best_solution = solution
                    best_messages = messages

            evaluated.sort(key=lambda x: (not x[1], x[0]))

            elite_count = max(1, self.population_size // 10)
            new_population = [list(item[2]) for item in evaluated[:elite_count]]

            while len(new_population) < self.population_size:
                parent1 = self._tournament_select(evaluated)
                parent2 = self._tournament_select(evaluated)
                child = self._ordered_crossover(parent1, parent2)
                child = self._mutate(child)
                new_population.append(child)

            population = new_population

        if best_solution is None:
            best_chromosome = list(self.customer_ids)
            best_solution = self._decode(best_chromosome)
            best_feasible, best_messages = _safe_check(self.instance, best_solution)
            best_score = self._fitness(best_solution, best_feasible, best_messages)

        runtime = time.perf_counter() - start_time

        return EnhancedGAResult(
            solution=best_solution,
            feasible=best_feasible,
            objective=_solution_distance(self.instance, best_solution),
            runtime=runtime,
            messages=best_messages,
            generations=self.generations,
            population_size=self.population_size,
            seed=self.seed,
        )

    def _initialize_population(self) -> List[List[int]]:
        population: List[List[int]] = []

        sorted_customers = sorted(
            self.customer_ids,
            key=lambda customer_id: self._initialization_score(
                self.instance, self.depot_id, customer_id
            ),
        )
        population.append(list(sorted_customers))

        nearest_first = sorted(
            self.customer_ids,
            key=lambda customer_id: _distance(self.instance, self.depot_id, customer_id),
        )
        population.append(list(nearest_first))

        while len(population) < self.population_size:
            chromosome = list(self.customer_ids)

            if self.random.random() < 0.5:
                chromosome.sort(
                    key=lambda customer_id: (
                        self._customer_ready_time(self.instance, customer_id),
                        self.random.random(),
                    )
                )
                chromosome = self._perturb(chromosome)
            else:
                self.random.shuffle(chromosome)

            population.append(chromosome)

        return population[: self.population_size]

    def _initialization_score(
        self,
        instance: EVRPTWInstance,
        depot_id: int,
        customer_id: int,
    ) -> float:
        """
        Score used for feasibility-oriented initialization.

        Smaller score means earlier position in the initial customer permutation.
        This combines time-window information and distance from the depot.
        """
        ready_time = self._customer_ready_time(instance, customer_id)

        try:
            depot_node = _get_node(instance, depot_id)
            customer_node = _get_node(instance, customer_id)
            depot_distance = _euclidean_distance(depot_node, customer_node)
        except Exception:
            depot_distance = 0.0

        return ready_time + 0.01 * depot_distance

    def _customer_ready_time(self, instance: EVRPTWInstance, node_id: int) -> float:
        try:
            node = _get_node(instance, node_id)
        except Exception:
            return float("inf")

        try:
            return float(getattr(node, "ready_time", float("inf")))
        except Exception:
            return float("inf")

    def _customer_due_time(self, node_id: int) -> float:
        try:
            node = _get_node(self.instance, node_id)
            return float(getattr(node, "due_time", float("inf")))
        except Exception:
            return float("inf")

    def _customer_demand(self, node_id: int) -> float:
        try:
            node = _get_node(self.instance, node_id)
            return float(getattr(node, "demand", 0.0))
        except Exception:
            return 0.0

    def _service_time(self, node_id: int) -> float:
        try:
            node = _get_node(self.instance, node_id)
            return float(getattr(node, "service_time", 0.0))
        except Exception:
            return 0.0

    def _perturb(self, chromosome: List[int]) -> List[int]:
        chromosome = list(chromosome)
        if len(chromosome) < 2:
            return chromosome

        swaps = max(1, len(chromosome) // 10)
        for _ in range(swaps):
            i = self.random.randrange(len(chromosome))
            j = self.random.randrange(len(chromosome))
            chromosome[i], chromosome[j] = chromosome[j], chromosome[i]

        return chromosome

    def _decode(self, chromosome: Sequence[int]) -> Solution:
        routes: List[Route] = []

        current_route: List[int] = [self.depot_id]
        current_load = 0.0
        current_battery = self.battery_capacity
        current_time = 0.0
        current_node = self.depot_id

        for customer_id in chromosome:
            demand = self._customer_demand(customer_id)

            if self._should_start_new_route(
                current_node=current_node,
                customer_id=customer_id,
                current_load=current_load,
                demand=demand,
                current_battery=current_battery,
                current_time=current_time,
            ):
                current_route = self._close_route_with_repair(current_route)
                routes.append(_make_route(current_route))

                current_route = [self.depot_id]
                current_load = 0.0
                current_battery = self.battery_capacity
                current_time = 0.0
                current_node = self.depot_id

            repaired_segment = self._battery_repair_segment(
                from_id=current_node,
                to_id=customer_id,
                current_battery=current_battery,
            )

            for next_node in repaired_segment[1:]:
                travel = _distance(self.instance, current_node, next_node)
                current_time += travel
                current_battery -= travel * self.energy_consumption_rate

                node_type = getattr(_get_node(self.instance, next_node), "node_type", "")
                if node_type == "station":
                    current_battery = self.battery_capacity

                if node_type == "customer":
                    ready = self._customer_ready_time(self.instance, next_node)
                    if current_time < ready:
                        current_time = ready
                    current_time += self._service_time(next_node)
                    current_load += self._customer_demand(next_node)

                current_route.append(next_node)
                current_node = next_node

        if len(current_route) > 1:
            current_route = self._close_route_with_repair(current_route)
            routes.append(_make_route(current_route))

        return _make_solution(routes)

    def _should_start_new_route(
        self,
        current_node: int,
        customer_id: int,
        current_load: float,
        demand: float,
        current_battery: float,
        current_time: float,
    ) -> bool:
        if len(self.customer_ids) == 0:
            return False

        if current_load + demand > self.vehicle_capacity:
            return True

        to_customer = _distance(self.instance, current_node, customer_id)
        customer_to_depot = _distance(self.instance, customer_id, self.depot_id)
        needed_energy = (to_customer + customer_to_depot) * self.energy_consumption_rate

        if needed_energy > current_battery and self.station_ids:
            station = self._nearest_station(current_node)
            if station is None:
                return True
            detour_energy = (
                _distance(self.instance, current_node, station)
                + _distance(self.instance, station, customer_id)
                + customer_to_depot
            ) * self.energy_consumption_rate
            if detour_energy > self.battery_capacity * 1.2:
                return True
        elif needed_energy > current_battery:
            return True

        estimated_arrival = current_time + to_customer
        due_time = self._customer_due_time(customer_id)

        if estimated_arrival > due_time:
            return True

        return False

    def _battery_repair_segment(
        self,
        from_id: int,
        to_id: int,
        current_battery: float,
    ) -> List[int]:
        direct_energy = _distance(self.instance, from_id, to_id) * self.energy_consumption_rate
        if direct_energy <= current_battery:
            return [from_id, to_id]

        station = self._best_station_between(from_id, to_id, current_battery)
        if station is not None:
            return [from_id, station, to_id]

        nearest_station = self._nearest_station(from_id)
        if nearest_station is not None:
            return [from_id, nearest_station, to_id]

        return [from_id, to_id]

    def _close_route_with_repair(self, route: List[int]) -> List[int]:
        if not route:
            return [self.depot_id, self.depot_id]

        if route[-1] == self.depot_id:
            return route

        last = route[-1]
        if not self.station_ids:
            return route + [self.depot_id]

        station = self._best_station_between(last, self.depot_id, self.battery_capacity)
        if station is not None:
            return route + [station, self.depot_id]

        return route + [self.depot_id]

    def _best_station_between(
        self,
        from_id: int,
        to_id: int,
        available_battery: float,
    ) -> Optional[int]:
        if not self.station_ids:
            return None

        best_station = None
        best_extra = float("inf")

        direct = _distance(self.instance, from_id, to_id)

        for station_id in self.station_ids:
            to_station = _distance(self.instance, from_id, station_id)
            station_to_target = _distance(self.instance, station_id, to_id)

            if to_station * self.energy_consumption_rate > available_battery:
                continue

            if station_to_target * self.energy_consumption_rate > self.battery_capacity:
                continue

            extra = to_station + station_to_target - direct
            if extra < best_extra:
                best_extra = extra
                best_station = station_id

        return best_station

    def _nearest_station(self, from_id: int) -> Optional[int]:
        if not self.station_ids:
            return None

        return min(
            self.station_ids,
            key=lambda station_id: _distance(self.instance, from_id, station_id),
        )

    def _fitness(self, solution: Solution, feasible: bool, messages: Sequence[str]) -> float:
        distance = _solution_distance(self.instance, solution)

        battery_violations = _message_count(messages, "battery")
        time_violations = _message_count(messages, "time")
        capacity_violations = _message_count(messages, "capacity")
        customer_violations = _message_count(messages, "customer")
        depot_violations = _message_count(messages, "depot")
        route_violations = _message_count(messages, "route")

        generic_violations = len(messages)

        penalty = (
            8000.0 * battery_violations
            + 8000.0 * time_violations
            + 6000.0 * capacity_violations
            + 10000.0 * customer_violations
            + 4000.0 * depot_violations
            + 2000.0 * route_violations
            + 1000.0 * generic_violations
        )

        if feasible:
            penalty *= 0.1

        return distance + penalty

    def _is_better(
        self,
        candidate_score: float,
        candidate_feasible: bool,
        best_score: float,
        best_feasible: bool,
    ) -> bool:
        if candidate_feasible and not best_feasible:
            return True
        if best_feasible and not candidate_feasible:
            return False
        return candidate_score < best_score

    def _tournament_select(
        self,
        evaluated: Sequence[Tuple[float, bool, List[int], Solution, List[str]]],
        k: int = 3,
    ) -> List[int]:
        k = max(1, min(k, len(evaluated)))
        candidates = self.random.sample(list(evaluated), k)
        candidates.sort(key=lambda x: (not x[1], x[0]))
        return list(candidates[0][2])

    def _ordered_crossover(self, parent1: Sequence[int], parent2: Sequence[int]) -> List[int]:
        n = len(parent1)
        if n <= 2:
            return list(parent1)

        a = self.random.randrange(n)
        b = self.random.randrange(n)
        if a > b:
            a, b = b, a

        child: List[Optional[int]] = [None] * n
        child[a : b + 1] = parent1[a : b + 1]

        used = set(x for x in child if x is not None)
        fill_values = [x for x in parent2 if x not in used]

        fill_index = 0
        for i in range(n):
            if child[i] is None:
                child[i] = fill_values[fill_index]
                fill_index += 1

        return [int(x) for x in child if x is not None]

    def _mutate(self, chromosome: Sequence[int]) -> List[int]:
        child = list(chromosome)
        n = len(child)

        if n < 2:
            return child

        if self.random.random() < 0.25:
            i = self.random.randrange(n)
            j = self.random.randrange(n)
            child[i], child[j] = child[j], child[i]

        if self.random.random() < 0.15 and n >= 4:
            i = self.random.randrange(n)
            j = self.random.randrange(n)
            if i > j:
                i, j = j, i
            child[i : j + 1] = reversed(child[i : j + 1])

        if self.random.random() < 0.20 and n >= 3:
            i = self.random.randrange(n)
            node = child.pop(i)
            j = self.random.randrange(len(child) + 1)
            child.insert(j, node)

        return child


def solve_ga_enhanced(
    instance: EVRPTWInstance,
    seed: Optional[int] = None,
    population_size: int = 80,
    generations: int = 80,
    random_seed: Optional[int] = None,
    **kwargs: Any,
) -> EnhancedGAResult:

    if random_seed is not None:
        seed = random_seed

    solver = GAEnhanced(
        instance=instance,
        seed=seed,
        population_size=population_size,
        generations=generations,
    )

    return solver.solve()


def solve(
    instance: EVRPTWInstance,
    seed: Optional[int] = None,
    population_size: int = 80,
    generations: int = 80,
    random_seed: Optional[int] = None,
    **kwargs: Any,
) -> EnhancedGAResult:
    """
    Alias for solve_ga_enhanced.
    """

    return solve_ga_enhanced(
        instance=instance,
        seed=seed,
        population_size=population_size,
        generations=generations,
        random_seed=random_seed,
        **kwargs,
    )