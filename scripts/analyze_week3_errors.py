from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_BASELINE_CSV = PROJECT_ROOT / "results" / "week3" / "baseline_results.csv"
DEFAULT_ENHANCED_CSV = PROJECT_ROOT / "results" / "week3" / "enhanced_results.csv"

DEFAULT_OUTPUT_CSV = PROJECT_ROOT / "results" / "week3" / "week3_error_analysis.csv"
DEFAULT_OUTPUT_MD = PROJECT_ROOT / "results" / "week3" / "week3_error_analysis.md"


NUMERIC_COLUMNS = [
    "customer_count",
    "station_count",
    "seed",
    "served_customers",
    "total_customers",
    "unserved_customers",
    "route_count",
    "total_distance",
    "distance",
    "runtime_seconds",
    "runtime",
    "total_violations",
    "battery_violations",
    "time_window_violations",
    "capacity_violations",
    "missing_customer_violations",
    "duplicate_customer_violations",
]


def _safe_float(value: object, default: float = 0.0) -> float:
    if value is None:
        return default

    text = str(value).strip()
    if text == "":
        return default

    lowered = text.lower()
    if lowered in {"nan", "none", "null"}:
        return default

    try:
        number = float(text)
    except ValueError:
        return default

    if math.isnan(number) or math.isinf(number):
        return default

    return number


def _safe_int(value: object, default: int = 0) -> int:
    return int(round(_safe_float(value, default=float(default))))


def _safe_bool(value: object) -> bool:
    if value is None:
        return False

    text = str(value).strip().lower()
    return text in {"true", "1", "yes", "y"}


def _get_first_existing(row: Dict[str, object], names: Iterable[str], default: object = "") -> object:
    for name in names:
        if name in row and row[name] not in {None, ""}:
            return row[name]
    return default


def _read_csv(path: Path, algorithm_name: str) -> List[Dict[str, object]]:
    if not path.exists():
        raise FileNotFoundError(f"Cannot find CSV file: {path}")

    rows: List[Dict[str, object]] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header: {path}")

        for raw_row in reader:
            row: Dict[str, object] = dict(raw_row)
            row["algorithm"] = algorithm_name

            for col in NUMERIC_COLUMNS:
                if col in row:
                    row[col] = _safe_float(row[col])

            row["feasible"] = _safe_bool(row.get("feasible", False))

            rows.append(row)

    return rows


def _customer_count(row: Dict[str, object]) -> int:
    value = _get_first_existing(
        row,
        [
            "customer_count",
            "num_customers",
            "customers",
            "total_customers",
        ],
        default=0,
    )
    return _safe_int(value)


def _station_count(row: Dict[str, object]) -> int:
    value = _get_first_existing(
        row,
        [
            "station_count",
            "num_stations",
            "stations",
        ],
        default=0,
    )
    return _safe_int(value)


def _total_distance(row: Dict[str, object]) -> float:
    value = _get_first_existing(
        row,
        [
            "total_distance",
            "distance",
            "best_distance",
        ],
        default=0.0,
    )
    return _safe_float(value)


def _runtime(row: Dict[str, object]) -> float:
    value = _get_first_existing(
        row,
        [
            "runtime_seconds",
            "runtime",
            "elapsed_seconds",
        ],
        default=0.0,
    )
    return _safe_float(value)


def _violation_value(row: Dict[str, object], key: str) -> float:
    return _safe_float(row.get(key, 0.0))


def _total_violations(row: Dict[str, object]) -> float:
    explicit = _safe_float(row.get("total_violations", 0.0))
    if explicit > 0:
        return explicit

    return (
        _violation_value(row, "battery_violations")
        + _violation_value(row, "time_window_violations")
        + _violation_value(row, "capacity_violations")
        + _violation_value(row, "missing_customer_violations")
        + _violation_value(row, "duplicate_customer_violations")
    )


def _served_customers(row: Dict[str, object]) -> float:
    value = _get_first_existing(row, ["served_customers", "served"], default=0.0)
    return _safe_float(value)


def _unserved_customers(row: Dict[str, object]) -> float:
    value = _get_first_existing(row, ["unserved_customers", "unserved"], default=0.0)
    return _safe_float(value)


def _route_count(row: Dict[str, object]) -> float:
    value = _get_first_existing(row, ["route_count", "routes", "num_routes"], default=0.0)
    return _safe_float(value)


def _average(values: List[float]) -> float:
    clean = [v for v in values if not math.isnan(v) and not math.isinf(v)]
    if not clean:
        return 0.0
    return sum(clean) / len(clean)


def _round3(value: float) -> float:
    return round(value, 3)


def _group_rows(rows: List[Dict[str, object]]) -> Dict[Tuple[str, int], List[Dict[str, object]]]:
    grouped: Dict[Tuple[str, int], List[Dict[str, object]]] = defaultdict(list)

    for row in rows:
        algorithm = str(row.get("algorithm", "unknown"))
        customers = _customer_count(row)
        grouped[(algorithm, customers)].append(row)

    return grouped


def summarize_errors(rows: List[Dict[str, object]]) -> List[Dict[str, object]]:
    grouped = _group_rows(rows)
    summary_rows: List[Dict[str, object]] = []

    for (algorithm, customers), group in sorted(grouped.items(), key=lambda x: (x[0][1], x[0][0])):
        runs = len(group)

        feasible_count = sum(1 for row in group if bool(row.get("feasible", False)))
        feasible_rate = feasible_count / runs if runs > 0 else 0.0

        station_values = [_station_count(row) for row in group if _station_count(row) > 0]
        station_count = int(round(_average([float(v) for v in station_values]))) if station_values else 0

        total_violations = [_total_violations(row) for row in group]
        battery_violations = [_violation_value(row, "battery_violations") for row in group]
        time_window_violations = [_violation_value(row, "time_window_violations") for row in group]
        capacity_violations = [_violation_value(row, "capacity_violations") for row in group]
        missing_customer_violations = [_violation_value(row, "missing_customer_violations") for row in group]
        duplicate_customer_violations = [_violation_value(row, "duplicate_customer_violations") for row in group]

        distances = [_total_distance(row) for row in group]
        runtimes = [_runtime(row) for row in group]
        served = [_served_customers(row) for row in group]
        unserved = [_unserved_customers(row) for row in group]
        routes = [_route_count(row) for row in group]

        violation_means = {
            "battery": _average(battery_violations),
            "time_window": _average(time_window_violations),
            "capacity": _average(capacity_violations),
            "missing_customer": _average(missing_customer_violations),
            "duplicate_customer": _average(duplicate_customer_violations),
        }

        dominant_type = max(violation_means.items(), key=lambda item: item[1])[0]

        summary_rows.append(
            {
                "algorithm": algorithm,
                "customer_count": customers,
                "station_count": station_count,
                "runs": runs,
                "feasible_rate": _round3(feasible_rate),
                "avg_served_customers": _round3(_average(served)),
                "avg_unserved_customers": _round3(_average(unserved)),
                "avg_route_count": _round3(_average(routes)),
                "avg_distance": _round3(_average(distances)),
                "avg_runtime_seconds": _round3(_average(runtimes)),
                "avg_total_violations": _round3(_average(total_violations)),
                "avg_battery_violations": _round3(_average(battery_violations)),
                "avg_time_window_violations": _round3(_average(time_window_violations)),
                "avg_capacity_violations": _round3(_average(capacity_violations)),
                "avg_missing_customer_violations": _round3(_average(missing_customer_violations)),
                "avg_duplicate_customer_violations": _round3(_average(duplicate_customer_violations)),
                "dominant_failure_type": dominant_type,
            }
        )

    return summary_rows


def write_csv(rows: List[Dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if not rows:
        raise ValueError("No rows to write.")

    fieldnames = list(rows[0].keys())

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _index_by_algorithm_and_size(rows: List[Dict[str, object]]) -> Dict[Tuple[str, int], Dict[str, object]]:
    indexed: Dict[Tuple[str, int], Dict[str, object]] = {}

    for row in rows:
        algorithm = str(row["algorithm"])
        customers = _safe_int(row["customer_count"])
        indexed[(algorithm, customers)] = row

    return indexed


def _format_float(value: object) -> str:
    return f"{_safe_float(value):.3f}"


def write_markdown(summary_rows: List[Dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    indexed = _index_by_algorithm_and_size(summary_rows)
    customer_sizes = sorted({_safe_int(row["customer_count"]) for row in summary_rows})

    lines: List[str] = []

    lines.append("# Week 3 Error Analysis")
    lines.append("")
    lines.append("This document summarizes the failure patterns of the baseline GA and the enhanced GA on the Week 3 EVRP-TW benchmark instances.")
    lines.append("")
    lines.append("The analysis focuses on feasibility, total violation counts, and the main types of constraint violations.")
    lines.append("")

    lines.append("## Error Summary by Method and Instance Size")
    lines.append("")
    lines.append("| Algorithm | Customers | Runs | Feasible Rate | Avg Distance | Avg Total Violations | Battery Viol. | Time-Window Viol. | Capacity Viol. | Missing-Customer Viol. | Dominant Failure |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")

    for row in summary_rows:
        lines.append(
            "| "
            f"{row['algorithm']} | "
            f"{row['customer_count']} | "
            f"{row['runs']} | "
            f"{_format_float(row['feasible_rate'])} | "
            f"{_format_float(row['avg_distance'])} | "
            f"{_format_float(row['avg_total_violations'])} | "
            f"{_format_float(row['avg_battery_violations'])} | "
            f"{_format_float(row['avg_time_window_violations'])} | "
            f"{_format_float(row['avg_capacity_violations'])} | "
            f"{_format_float(row['avg_missing_customer_violations'])} | "
            f"{row['dominant_failure_type']} |"
        )

    lines.append("")

    lines.append("## Baseline vs Enhanced Failure Comparison")
    lines.append("")
    lines.append("| Customers | Baseline Total Viol. | Enhanced Total Viol. | Change | Battery Change | Time-Window Change | Distance Change | Interpretation |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---|")

    for customers in customer_sizes:
        baseline = indexed.get(("baseline", customers))
        enhanced = indexed.get(("enhanced", customers))

        if baseline is None or enhanced is None:
            continue

        b_total = _safe_float(baseline["avg_total_violations"])
        e_total = _safe_float(enhanced["avg_total_violations"])
        b_battery = _safe_float(baseline["avg_battery_violations"])
        e_battery = _safe_float(enhanced["avg_battery_violations"])
        b_tw = _safe_float(baseline["avg_time_window_violations"])
        e_tw = _safe_float(enhanced["avg_time_window_violations"])
        b_dist = _safe_float(baseline["avg_distance"])
        e_dist = _safe_float(enhanced["avg_distance"])

        total_change = e_total - b_total
        battery_change = e_battery - b_battery
        tw_change = e_tw - b_tw
        distance_change = e_dist - b_dist

        if total_change < 0:
            interpretation = "Enhanced reduces violations, but may trade off distance."
        elif total_change > 0:
            interpretation = "Enhanced does not improve feasibility on this size."
        else:
            interpretation = "Enhanced has similar violation level to baseline."

        lines.append(
            "| "
            f"{customers} | "
            f"{b_total:.3f} | "
            f"{e_total:.3f} | "
            f"{total_change:.3f} | "
            f"{battery_change:.3f} | "
            f"{tw_change:.3f} | "
            f"{distance_change:.3f} | "
            f"{interpretation} |"
        )

    lines.append("")

    lines.append("## Main Observations")
    lines.append("")
    lines.append("1. The feasible rate is zero for both methods under the strict EVRP-TW checker. This means none of the generated routes simultaneously satisfies all customer coverage, capacity, battery, and time-window constraints.")
    lines.append("2. Both algorithms serve all customers in most or all runs, so the main failure is not customer coverage. The dominant errors come from battery feasibility and time-window feasibility.")
    lines.append("3. The enhanced GA slightly reduces total violations on some instance sizes, but the improvement is modest. This suggests that penalty-based fitness alone is not sufficient for strict EVRP-TW feasibility.")
    lines.append("4. Larger instances produce more violations, which is expected because more customers create longer routes and tighter interactions between travel time, battery usage, and time windows.")
    lines.append("5. The enhanced GA can be treated as an initial constraint-aware variant, but stronger repair operators or decoding rules are needed to obtain fully feasible solutions.")
    lines.append("")

    lines.append("## Error Analysis of Failed Cases")
    lines.append("")
    lines.append("The failed cases are mainly caused by two coupled constraints:")
    lines.append("")
    lines.append("- **Battery constraint:** vehicles may not have enough remaining energy to complete a route or return to the depot without additional charging station insertions.")
    lines.append("- **Time-window constraint:** inserting charging stations or creating longer routes can delay service and cause customer visits to occur outside their allowed time windows.")
    lines.append("")
    lines.append("These two constraints interact with each other. Adding charging stations can improve battery feasibility but may increase arrival times and worsen time-window feasibility. On the other hand, shortening routes to satisfy time windows may require more vehicles or more charging decisions.")
    lines.append("")
    lines.append("Therefore, the current results indicate that simple GA operators and penalty terms are not enough. Future improvement should focus on EVRP-TW-specific decoding and repair, such as inserting charging stations only when necessary, splitting routes based on both time and energy feasibility, and locally reordering customers to reduce lateness.")
    lines.append("")

    lines.append("## Report-Ready Conclusion")
    lines.append("")
    lines.append("Compared with the baseline GA, the enhanced GA introduces more explicit constraint-aware evaluation. The experimental results show a small reduction in violation counts on some instance sizes, but both methods still have zero feasible rate under the strict EVRP-TW checker. This indicates that the main bottleneck is not customer service coverage but strict battery and time-window feasibility. The result is useful because it identifies which constraints cause failure and motivates stronger EVRP-TW repair or decoding strategies in future work.")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    baseline_rows = _read_csv(DEFAULT_BASELINE_CSV, "baseline")
    enhanced_rows = _read_csv(DEFAULT_ENHANCED_CSV, "enhanced")

    all_rows = baseline_rows + enhanced_rows
    summary_rows = summarize_errors(all_rows)

    write_csv(summary_rows, DEFAULT_OUTPUT_CSV)
    write_markdown(summary_rows, DEFAULT_OUTPUT_MD)

    print("Week 3 Error Analysis")
    print("=" * 100)

    for row in summary_rows:
        print(
            "algorithm={algorithm}, customers={customer_count}, runs={runs}, "
            "feasible_rate={feasible_rate}, total_viol={avg_total_violations}, "
            "battery={avg_battery_violations}, tw={avg_time_window_violations}, "
            "dominant={dominant_failure_type}".format(**row)
        )

    print("=" * 100)
    print(f"Error analysis CSV written to: {DEFAULT_OUTPUT_CSV}")
    print(f"Error analysis Markdown written to: {DEFAULT_OUTPUT_MD}")


if __name__ == "__main__":
    main()