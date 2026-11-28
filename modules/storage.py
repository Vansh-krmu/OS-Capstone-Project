"""Disk scheduling algorithms and terminal-facing helpers.

FCFS and SSTF use simple lists and loops so the head movement decisions are
easy to inspect. Algorithm functions return plain dictionaries and do not
perform input or output themselves.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Iterable

try:
    from tabulate import tabulate
except ImportError:  # Keep algorithms importable before dependencies install.
    tabulate = None

LOGGER = logging.getLogger("os_simulator")


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_disk_input(
    requests: Iterable[int], head_start: int, max_cylinder: int
) -> tuple[list[int], int, int]:
    """Validate a queue and the inclusive cylinder range ``0..max_cylinder``."""
    if not _is_integer(max_cylinder) or max_cylinder < 0:
        raise ValueError("max_cylinder must be a non-negative integer")
    if not _is_integer(head_start) or not 0 <= head_start <= max_cylinder:
        raise ValueError(f"head_start must be between 0 and {max_cylinder}")

    request_list = list(requests)
    if not request_list:
        raise ValueError("request queue must contain at least one cylinder")
    for request in request_list:
        if not _is_integer(request) or not 0 <= request <= max_cylinder:
            raise ValueError(f"every request must be between 0 and {max_cylinder}")
    return request_list, head_start, max_cylinder


def _record_movement(
    trace: list[dict[str, int]],
    step: int,
    request: int,
    head_before: int,
) -> int:
    movement = abs(request - head_before)
    trace.append(
        {
            "step": step,
            "requested_cylinder": request,
            "head_before": head_before,
            "head_after": request,
            "movement": movement,
        }
    )
    return movement


def _new_result(
    algorithm: str,
    requests: list[int],
    head_start: int,
    max_cylinder: int,
    trace: list[dict[str, int]],
) -> dict[str, object]:
    total_movement = sum(step["movement"] for step in trace)
    return {
        "algorithm": algorithm,
        "request_queue": requests,
        "initial_head": head_start,
        "max_cylinder": max_cylinder,
        "servicing_order": [step["requested_cylinder"] for step in trace],
        "trace": trace,
        "head_movements": [step["movement"] for step in trace],
        "total_head_movement": total_movement,
        "average_head_movement_per_request": total_movement / len(requests),
    }


def disk_fcfs(
    requests: list[int], head_start: int, max_cylinder: int
) -> dict[str, object]:
    """Service disk requests in their original First Come First Served order."""
    LOGGER.info("Disk scheduling algorithm selected: FCFS")
    try:
        request_list, head, maximum = validate_disk_input(requests, head_start, max_cylinder)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid disk FCFS input: %s", error)
        raise
    trace: list[dict[str, int]] = []
    for step, request in enumerate(request_list, start=1):
        _record_movement(trace, step, request, head)
        head = request
    result = _new_result("FCFS", request_list, head_start, maximum, trace)
    LOGGER.info("Disk scheduling simulation completed: FCFS")
    return result


def disk_sstf(
    requests: list[int], head_start: int, max_cylinder: int
) -> dict[str, object]:
    """Service the closest pending request, breaking ties by queue order."""
    LOGGER.info("Disk scheduling algorithm selected: SSTF")
    try:
        request_list, head, maximum = validate_disk_input(requests, head_start, max_cylinder)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid disk SSTF input: %s", error)
        raise
    pending = list(enumerate(request_list))
    trace: list[dict[str, int]] = []

    for step in range(1, len(request_list) + 1):
        original_index, request = min(
            pending, key=lambda item: (abs(item[1] - head), item[0])
        )
        pending.remove((original_index, request))
        _record_movement(trace, step, request, head)
        head = request
    result = _new_result("SSTF", request_list, head_start, maximum, trace)
    LOGGER.info("Disk scheduling simulation completed: SSTF")
    return result


def _dataset_entry(data: dict[str, Any], index: int) -> dict[str, object]:
    if not isinstance(data, dict):
        raise ValueError(f"dataset {index} must be a JSON object")
    required = {"request_queue", "initial_head", "max_cylinder"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"dataset {index} is missing: {', '.join(sorted(missing))}")
    name = data.get("name", f"dataset-{index}")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"dataset {index} name must be a non-empty string")
    requests, head_start, max_cylinder = validate_disk_input(
        data["request_queue"], data["initial_head"], data["max_cylinder"]
    )
    return {
        "name": name,
        "request_queue": requests,
        "initial_head": head_start,
        "max_cylinder": max_cylinder,
    }


def load_disk_datasets(path: str | Path) -> list[dict[str, object]]:
    """Load one or more disk scheduling scenarios from JSON."""
    json_path = Path(path)
    try:
        with json_path.open(encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError as error:
        LOGGER.warning("Dataset loading failed: %s", json_path)
        raise ValueError(f"dataset not found: {json_path}") from error
    except json.JSONDecodeError as error:
        LOGGER.warning("Malformed dataset JSON: %s", json_path)
        raise ValueError(f"invalid JSON in dataset {json_path}: {error.msg}") from error

    if isinstance(data, dict) and "datasets" in data:
        entries = data["datasets"]
    elif isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        entries = [data]
    else:
        entries = None
    if not isinstance(entries, list) or not entries:
        raise ValueError("dataset must contain a non-empty 'datasets' list")
    datasets = [_dataset_entry(entry, index) for index, entry in enumerate(entries, start=1)]
    LOGGER.info("Dataset loaded: %s (%d disk scenarios)", json_path, len(datasets))
    return datasets


def read_manual_input() -> dict[str, object]:
    """Read one disk scheduling scenario from the terminal."""
    raw_requests = input("Disk request queue (space or comma separated): ").strip()
    if not raw_requests:
        raise ValueError("request queue cannot be empty")
    try:
        requests = [int(value) for value in raw_requests.replace(",", " ").split()]
        head_start = int(input("Initial disk head position: ").strip())
        max_cylinder = int(input("Maximum cylinder number: ").strip())
    except ValueError as error:
        raise ValueError("requests, head position, and maximum cylinder must be integers") from error
    requests, head_start, max_cylinder = validate_disk_input(requests, head_start, max_cylinder)
    return {
        "name": "manual-input",
        "request_queue": requests,
        "initial_head": head_start,
        "max_cylinder": max_cylinder,
    }


def compare_algorithms(
    requests: list[int], head_start: int, max_cylinder: int
) -> list[dict[str, object]]:
    """Run FCFS and SSTF against the same validated input."""
    request_list, head, maximum = validate_disk_input(requests, head_start, max_cylinder)
    return [
        disk_fcfs(request_list, head, maximum),
        disk_sstf(request_list, head, maximum),
    ]


def _table(rows: list[dict[str, object]]) -> str:
    if tabulate is None:
        raise RuntimeError("tabulate is required for table output; install requirements.txt")
    return tabulate(rows, headers="keys", tablefmt="grid")


def format_trace(result: dict[str, object]) -> str:
    """Format the chronological head movement trace."""
    rows = [
        {
            "Step": step["step"],
            "Requested cylinder": step["requested_cylinder"],
            "Head before": step["head_before"],
            "Head after": step["head_after"],
            "Movement": step["movement"],
        }
        for step in result["trace"]  # type: ignore[union-attr]
    ]
    return _table(rows)


def format_result(result: dict[str, object], include_trace: bool = True) -> str:
    """Format summary values and optionally the complete movement trace."""
    summary = [
        {
            "Algorithm": result["algorithm"],
            "Servicing order": result["servicing_order"],
            "Total movement": result["total_head_movement"],
            "Average movement": round(result["average_head_movement_per_request"], 2),
        }
    ]
    output = _table(summary)
    if include_trace:
        output += "\n\nHead movement trace:\n" + format_trace(result)
    return output


def format_comparison(results: Iterable[dict[str, object]]) -> str:
    """Format a comparison table for FCFS and SSTF."""
    rows = [
        {
            "Algorithm": result["algorithm"],
            "Total movement": result["total_head_movement"],
            "Average movement": round(result["average_head_movement_per_request"], 2),
            "Servicing order": result["servicing_order"],
        }
        for result in results
    ]
    if not rows:
        raise ValueError("at least one result is required for comparison")
    return _table(rows)


def _run_cli(args: argparse.Namespace) -> None:
    datasets = load_disk_datasets(args.json) if args.json else [read_manual_input()]
    for dataset in datasets:
        print(f"\nDataset: {dataset['name']}")
        results = compare_algorithms(
            dataset["request_queue"], dataset["initial_head"], dataset["max_cylinder"]
        )
        for result in results:
            print(f"\n{result['algorithm']}\n{format_result(result)}")
        print("\nAlgorithm comparison:\n" + format_comparison(results))


def main() -> None:
    parser = argparse.ArgumentParser(description="Disk scheduling simulator")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--json", type=Path, help="load disk scenarios from JSON")
    source.add_argument("--manual", action="store_true", help="read one scenario interactively")
    args = parser.parse_args()
    try:
        _run_cli(args)
    except (OSError, TypeError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

