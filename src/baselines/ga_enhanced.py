from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple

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

    for node in getattr(instance, "nodes", []):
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

                if self.random.random() < 0.35:
                    child = self._reinsertion_repair(child, attempts=4)

                new_population.append(child)

            population = new_population

        if best_chromosome is not None:
            polished = self._reinsertion_repair(best_chromosome, attempts=12)
            polished_solution = self._decode(polished)
            polished_feasible, polished_messages = _safe_check(self.instance, polished_solution)
            polished_score = self._fitness(polished_solution, polished_feasible, polished_messages)

            if self._is_better(polished_score, polished_feasible, best_score, best_feasible):
                best_score = polished_score
                best_feasible = polished_feasible
                best_chromosome = polished
                best_solution = polished_solution
                best_messages = polished_messages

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

        sorted_by_time = sorted(
            self.customer_ids,
            key=lambda customer_id: self._initialization_score(
                self.instance,
                self.depot_id,
                customer_id,
            ),
        )
        population.append(list(sorted_by_time))

        sorted_by_due_time = sorted(
            self.customer_ids,
            key=lambda customer_id: (
                self._customer_due_time(customer_id),
                self._customer_ready_time(self.instance, customer_id),
                _distance(self.instance, self.depot_id, customer_id),
            ),
        )
        population.append(list(sorted_by_due_time))

        nearest_first = sorted(
            self.customer_ids,
            key=lambda customer_id: _distance(self.instance, self.depot_id, customer_id),
        )
        population.append(list(nearest_first))

        angle_sorted = sorted(
            self.customer_ids,
            key=lambda customer_id: self._angle_from_depot(customer_id),
        )
        population.append(list(angle_sorted))

        while len(population) < self.population_size:
            chromosome = list(self.customer_ids)

            r = self.random.random()

            if r < 0.35:
                chromosome.sort(
                    key=lambda customer_id: (
                        self._customer_ready_time(self.instance, customer_id),
                        self.random.random(),
                    )
                )
                chromosome = self._perturb(chromosome)

            elif r < 0.70:
                chromosome.sort(
                    key=lambda customer_id: (
                        self._customer_due_time(customer_id),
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
        ready_time = self._customer_ready_time(instance, customer_id)
        due_time = self._customer_due_time(customer_id)

        try:
            depot_node = _get_node(instance, depot_id)
            customer_node = _get_node(instance, customer_id)
            depot_distance = _euclidean_distance(depot_node, customer_node)
        except Exception:
            depot_distance = 0.0

        return 0.45 * ready_time + 0.45 * due_time + 0.10 * depot_distance

    def _angle_from_depot(self, customer_id: int) -> float:
        try:
            depot = _get_node(self.instance, self.depot_id)
            customer = _get_node(self.instance, customer_id)

            dx = float(getattr(customer, "x", 0.0)) - float(getattr(depot, "x", 0.0))
            dy = float(getattr(customer, "y", 0.0)) - float(getattr(depot, "y", 0.0))

            return math.atan2(dy, dx)
        except Exception:
            return 0.0

    def _customer_ready_time(self, instance: EVRPTWInstance, node_id: int) -> float:
        try:
            node = _get_node(instance, node_id)
            return float(getattr(node, "ready_time", 0.0))
        except Exception:
            return 0.0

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
                close_path = self._battery_repair_path(
                    from_id=current_node,
                    to_id=self.depot_id,
                    current_battery=current_battery,
                    max_stations=2,
                )

                current_route, current_battery, current_time, current_node, current_load = (
                    self._append_path_to_route(
                        current_route=current_route,
                        path=close_path,
                        current_battery=current_battery,
                        current_time=current_time,
                        current_node=current_node,
                        current_load=current_load,
                    )
                )

                routes.append(_make_route(current_route))

                current_route = [self.depot_id]
                current_load = 0.0
                current_battery = self.battery_capacity
                current_time = 0.0
                current_node = self.depot_id

            path = self._battery_repair_path(
                from_id=current_node,
                to_id=customer_id,
                current_battery=current_battery,
                max_stations=2,
            )

            current_route, current_battery, current_time, current_node, current_load = (
                self._append_path_to_route(
                    current_route=current_route,
                    path=path,
                    current_battery=current_battery,
                    current_time=current_time,
                    current_node=current_node,
                    current_load=current_load,
                )
            )

        if len(current_route) > 1:
            close_path = self._battery_repair_path(
                from_id=current_node,
                to_id=self.depot_id,
                current_battery=current_battery,
                max_stations=2,
            )

            current_route, current_battery, current_time, current_node, current_load = (
                self._append_path_to_route(
                    current_route=current_route,
                    path=close_path,
                    current_battery=current_battery,
                    current_time=current_time,
                    current_node=current_node,
                    current_load=current_load,
                )
            )

            routes.append(_make_route(current_route))

        return _make_solution(routes)

    def _append_path_to_route(
        self,
        current_route: List[int],
        path: List[int],
        current_battery: float,
        current_time: float,
        current_node: int,
        current_load: float,
    ) -> Tuple[List[int], float, float, int, float]:
        if not path:
            return current_route, current_battery, current_time, current_node, current_load

        for next_node in path[1:]:
            travel = _distance(self.instance, current_node, next_node)

            current_time += travel
            current_battery -= travel * self.energy_consumption_rate

            node_type = getattr(_get_node(self.instance, next_node), "node_type", "")

            if node_type == "station":
                current_battery = self.battery_capacity

            elif node_type == "customer":
                ready = self._customer_ready_time(self.instance, next_node)

                if current_time < ready:
                    current_time = ready

                current_time += self._service_time(next_node)
                current_load += self._customer_demand(next_node)

            current_route.append(next_node)
            current_node = next_node

        return current_route, current_battery, current_time, current_node, current_load

    def _should_start_new_route(
        self,
        current_node: int,
        customer_id: int,
        current_load: float,
        demand: float,
        current_battery: float,
        current_time: float,
    ) -> bool:
        if current_load + demand > self.vehicle_capacity:
            return True

        to_customer = _distance(self.instance, current_node, customer_id)
        estimated_arrival = current_time + to_customer
        due_time = self._customer_due_time(customer_id)

        if estimated_arrival > due_time:
            return True

        path_to_customer = self._battery_repair_path(
            from_id=current_node,
            to_id=customer_id,
            current_battery=current_battery,
            max_stations=2,
        )

        if not self._path_energy_feasible(path_to_customer, current_battery):
            return True

        battery_after_customer = self._simulate_battery_after_path(
            path_to_customer,
            current_battery,
        )

        path_back_depot = self._battery_repair_path(
            from_id=customer_id,
            to_id=self.depot_id,
            current_battery=battery_after_customer,
            max_stations=2,
        )

        if not self._path_energy_feasible(path_back_depot, battery_after_customer):
            return True

        return False

    def _battery_repair_path(
        self,
        from_id: int,
        to_id: int,
        current_battery: float,
        max_stations: int = 2,
    ) -> List[int]:
        direct_energy = _distance(self.instance, from_id, to_id) * self.energy_consumption_rate

        if direct_energy <= current_battery:
            return [from_id, to_id]

        one_station = self._best_one_station_path(from_id, to_id, current_battery)
        if one_station is not None:
            return one_station

        if max_stations >= 2:
            two_station = self._best_two_station_path(from_id, to_id, current_battery)
            if two_station is not None:
                return two_station

        nearest_station = self._nearest_reachable_station(from_id, current_battery)
        if nearest_station is not None:
            return [from_id, nearest_station, to_id]

        return [from_id, to_id]

    def _best_one_station_path(
        self,
        from_id: int,
        to_id: int,
        current_battery: float,
    ) -> Optional[List[int]]:
        if not self.station_ids:
            return None

        best_path = None
        best_extra = float("inf")
        direct = _distance(self.instance, from_id, to_id)

        for station_id in self.station_ids:
            d1 = _distance(self.instance, from_id, station_id)
            d2 = _distance(self.instance, station_id, to_id)

            if d1 * self.energy_consumption_rate > current_battery:
                continue

            if d2 * self.energy_consumption_rate > self.battery_capacity:
                continue

            extra = d1 + d2 - direct

            if extra < best_extra:
                best_extra = extra
                best_path = [from_id, station_id, to_id]

        return best_path

    def _best_two_station_path(
        self,
        from_id: int,
        to_id: int,
        current_battery: float,
    ) -> Optional[List[int]]:
        if len(self.station_ids) < 2:
            return None

        best_path = None
        best_extra = float("inf")
        direct = _distance(self.instance, from_id, to_id)

        candidate_first_stations = sorted(
            self.station_ids,
            key=lambda s: _distance(self.instance, from_id, s),
        )[: min(8, len(self.station_ids))]

        candidate_second_stations = sorted(
            self.station_ids,
            key=lambda s: _distance(self.instance, s, to_id),
        )[: min(8, len(self.station_ids))]

        for s1 in candidate_first_stations:
            d1 = _distance(self.instance, from_id, s1)

            if d1 * self.energy_consumption_rate > current_battery:
                continue

            for s2 in candidate_second_stations:
                if s1 == s2:
                    continue

                d2 = _distance(self.instance, s1, s2)
                d3 = _distance(self.instance, s2, to_id)

                if d2 * self.energy_consumption_rate > self.battery_capacity:
                    continue

                if d3 * self.energy_consumption_rate > self.battery_capacity:
                    continue

                extra = d1 + d2 + d3 - direct

                if extra < best_extra:
                    best_extra = extra
                    best_path = [from_id, s1, s2, to_id]

        return best_path

    def _path_energy_feasible(self, path: List[int], current_battery: float) -> bool:
        if len(path) < 2:
            return True

        battery = current_battery

        for i in range(len(path) - 1):
            from_id = path[i]
            to_id = path[i + 1]
            energy = _distance(self.instance, from_id, to_id) * self.energy_consumption_rate

            if energy > battery:
                return False

            battery -= energy

            node_type = getattr(_get_node(self.instance, to_id), "node_type", "")

            if node_type == "station":
                battery = self.battery_capacity

        return True

    def _simulate_battery_after_path(self, path: List[int], current_battery: float) -> float:
        battery = current_battery

        for i in range(len(path) - 1):
            from_id = path[i]
            to_id = path[i + 1]
            energy = _distance(self.instance, from_id, to_id) * self.energy_consumption_rate

            battery -= energy

            node_type = getattr(_get_node(self.instance, to_id), "node_type", "")

            if node_type == "station":
                battery = self.battery_capacity

        return battery

    def _nearest_reachable_station(
        self,
        from_id: int,
        current_battery: float,
    ) -> Optional[int]:
        reachable = []

        for station_id in self.station_ids:
            energy = _distance(self.instance, from_id, station_id) * self.energy_consumption_rate

            if energy <= current_battery:
                reachable.append(station_id)

        if not reachable:
            return None

        return min(
            reachable,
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
            30000.0 * battery_violations
            + 30000.0 * time_violations
            + 15000.0 * capacity_violations
            + 40000.0 * customer_violations
            + 10000.0 * depot_violations
            + 8000.0 * route_violations
            + 3000.0 * generic_violations
        )

        if feasible:
            penalty *= 0.01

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

        if self.random.random() < 0.20 and n >= 4:
            i = self.random.randrange(n)
            j = self.random.randrange(n)

            if i > j:
                i, j = j, i

            child[i : j + 1] = reversed(child[i : j + 1])

        if self.random.random() < 0.35 and n >= 3:
            i = self.random.randrange(n)
            node = child.pop(i)
            j = self.random.randrange(len(child) + 1)
            child.insert(j, node)

        if self.random.random() < 0.20 and n >= 6:
            block_size = self.random.randint(2, min(5, n // 2))
            start = self.random.randrange(0, n - block_size + 1)
            block = child[start : start + block_size]
            rest = child[:start] + child[start + block_size :]
            insert_pos = self.random.randrange(len(rest) + 1)
            child = rest[:insert_pos] + block + rest[insert_pos:]

        return child

    def _reinsertion_repair(self, chromosome: Sequence[int], attempts: int = 4) -> List[int]:
        best = list(chromosome)

        if len(best) < 3:
            return best

        best_solution = self._decode(best)
        best_feasible, best_messages = _safe_check(self.instance, best_solution)
        best_score = self._fitness(best_solution, best_feasible, best_messages)

        for _ in range(attempts):
            candidate = self._single_customer_reinsert(best)
            candidate = self._accept_if_better(
                current=best,
                candidate=candidate,
                current_score=best_score,
                current_feasible=best_feasible,
            )

            candidate_solution = self._decode(candidate)
            candidate_feasible, candidate_messages = _safe_check(self.instance, candidate_solution)
            candidate_score = self._fitness(
                candidate_solution,
                candidate_feasible,
                candidate_messages,
            )

            if self._is_better(candidate_score, candidate_feasible, best_score, best_feasible):
                best = candidate
                best_score = candidate_score
                best_feasible = candidate_feasible
                best_messages = candidate_messages

            if len(best) >= 6 and self.random.random() < 0.6:
                candidate = self._block_reinsert(best)

                candidate_solution = self._decode(candidate)
                candidate_feasible, candidate_messages = _safe_check(
                    self.instance,
                    candidate_solution,
                )
                candidate_score = self._fitness(
                    candidate_solution,
                    candidate_feasible,
                    candidate_messages,
                )

                if self._is_better(candidate_score, candidate_feasible, best_score, best_feasible):
                    best = candidate
                    best_score = candidate_score
                    best_feasible = candidate_feasible
                    best_messages = candidate_messages

        return best

    def _single_customer_reinsert(self, chromosome: Sequence[int]) -> List[int]:
        n = len(chromosome)

        if n < 3:
            return list(chromosome)

        original = list(chromosome)

        remove_index = self.random.randrange(n)
        node = original.pop(remove_index)

        candidate_positions = list(range(len(original) + 1))
        self.random.shuffle(candidate_positions)
        candidate_positions = candidate_positions[: min(10, len(candidate_positions))]

        best_candidate = list(chromosome)
        best_solution = self._decode(best_candidate)
        best_feasible, best_messages = _safe_check(self.instance, best_solution)
        best_score = self._fitness(best_solution, best_feasible, best_messages)

        for pos in candidate_positions:
            candidate = original[:pos] + [node] + original[pos:]

            solution = self._decode(candidate)
            feasible, messages = _safe_check(self.instance, solution)
            score = self._fitness(solution, feasible, messages)

            if self._is_better(score, feasible, best_score, best_feasible):
                best_candidate = candidate
                best_score = score
                best_feasible = feasible
                best_messages = messages

        return best_candidate

    def _block_reinsert(self, chromosome: Sequence[int]) -> List[int]:
        n = len(chromosome)

        if n < 6:
            return list(chromosome)

        block_size = self.random.randint(2, min(6, max(2, n // 5)))
        start = self.random.randrange(0, n - block_size + 1)

        original = list(chromosome)
        block = original[start : start + block_size]
        rest = original[:start] + original[start + block_size :]

        candidate_positions = list(range(len(rest) + 1))
        self.random.shuffle(candidate_positions)
        candidate_positions = candidate_positions[: min(8, len(candidate_positions))]

        best_candidate = list(chromosome)
        best_solution = self._decode(best_candidate)
        best_feasible, best_messages = _safe_check(self.instance, best_solution)
        best_score = self._fitness(best_solution, best_feasible, best_messages)

        for pos in candidate_positions:
            candidate = rest[:pos] + block + rest[pos:]

            solution = self._decode(candidate)
            feasible, messages = _safe_check(self.instance, solution)
            score = self._fitness(solution, feasible, messages)

            if self._is_better(score, feasible, best_score, best_feasible):
                best_candidate = candidate
                best_score = score
                best_feasible = feasible
                best_messages = messages

        return best_candidate

    def _accept_if_better(
        self,
        current: List[int],
        candidate: List[int],
        current_score: float,
        current_feasible: bool,
    ) -> List[int]:
        candidate_solution = self._decode(candidate)
        candidate_feasible, candidate_messages = _safe_check(self.instance, candidate_solution)
        candidate_score = self._fitness(candidate_solution, candidate_feasible, candidate_messages)

        if self._is_better(candidate_score, candidate_feasible, current_score, current_feasible):
            return candidate

        return current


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
    return solve_ga_enhanced(
        instance=instance,
        seed=seed,
        population_size=population_size,
        generations=generations,
        random_seed=random_seed,
        **kwargs,
    )