"""Banker's Algorithm and terminal-facing deadlock management helpers.

The safety algorithm is implemented with ordinary lists and loops so each
decision is easy to follow in a university viva. Algorithm functions return
plain dictionaries; input and table formatting are kept in separate helpers.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Iterable

try:
    from tabulate import tabulate
except ImportError:  # Keep the algorithm importable before dependencies install.
    tabulate = None

LOGGER = logging.getLogger("os_simulator")


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_vector(vector: Iterable[int], name: str, expected_length: int | None = None) -> list[int]:
    if not isinstance(vector, (list, tuple)):
        raise ValueError(f"{name} must be a list of integers")
    values = list(vector)
    if expected_length is not None and len(values) != expected_length:
        raise ValueError(f"{name} must contain exactly {expected_length} resources")
    for value in values:
        if not _is_integer(value) or value < 0:
            raise ValueError(f"{name} must contain only non-negative integers")
    return values


def _validate_matrix(
    matrix: Iterable[Iterable[int]], name: str, process_count: int, resource_count: int
) -> list[list[int]]:
    if not isinstance(matrix, (list, tuple)):
        raise ValueError(f"{name} must be a matrix represented by a list of rows")
    rows = list(matrix)
    if len(rows) != process_count:
        raise ValueError(f"{name} must contain exactly {process_count} process rows")
    validated_rows = []
    for row_number, row in enumerate(rows, start=1):
        try:
            values = list(row)
        except TypeError as error:
            raise ValueError(f"{name} row {row_number} must be a list of integers") from error
        if len(values) != resource_count:
            raise ValueError(
                f"{name} row {row_number} must contain exactly {resource_count} resources"
            )
        for value in values:
            if not _is_integer(value) or value < 0:
                raise ValueError(f"{name} must contain only non-negative integers")
        validated_rows.append(values)
    return validated_rows


def validate_system(
    allocation: list[list[int]],
    maximum: list[list[int]],
    available: list[int],
    process_count: int | None = None,
    resource_count: int | None = None,
) -> tuple[list[list[int]], list[list[int]], list[int]]:
    """Validate dimensions, values, and allocation limits for a system."""
    if not isinstance(allocation, (list, tuple)) or not allocation:
        raise ValueError("allocation must contain at least one process row")
    if process_count is None:
        process_count = len(allocation)
    if not _is_integer(process_count) or process_count <= 0:
        raise ValueError("number of processes must be a positive integer")
    if resource_count is None:
        if not allocation or not isinstance(allocation[0], (list, tuple)):
            raise ValueError("number of resource types could not be determined")
        resource_count = len(allocation[0])
    if not _is_integer(resource_count) or resource_count <= 0:
        raise ValueError("number of resource types must be a positive integer")

    allocation_matrix = _validate_matrix(allocation, "allocation", process_count, resource_count)
    maximum_matrix = _validate_matrix(maximum, "maximum", process_count, resource_count)
    available_vector = _validate_vector(available, "available", resource_count)
    for process_index in range(process_count):
        for resource_index in range(resource_count):
            if allocation_matrix[process_index][resource_index] > maximum_matrix[process_index][resource_index]:
                raise ValueError(
                    "allocation cannot exceed maximum for "
                    f"process P{process_index} and resource R{resource_index}"
                )
    return allocation_matrix, maximum_matrix, available_vector


def _calculate_need(allocation: list[list[int]], maximum: list[list[int]]) -> list[list[int]]:
    return [
        [maximum[row][column] - allocation[row][column] for column in range(len(maximum[row]))]
        for row in range(len(maximum))
    ]


def _can_finish(need_row: list[int], work: list[int]) -> bool:
    return all(need <= available for need, available in zip(need_row, work))


def bankers_algorithm(
    allocation: list[list[int]],
    maximum: list[list[int]],
    available: list[int],
    process_count: int | None = None,
    resource_count: int | None = None,
) -> dict[str, object]:
    """Run Banker's safety algorithm and return matrices, trace, and state.

    ``UNSAFE`` means that no complete safe sequence was found. It is not
    reported as a confirmed current deadlock because a safety result alone
    does not establish that all processes are presently blocked.
    """
    LOGGER.info("Deadlock algorithm selected: Banker's Algorithm")
    try:
        allocation_matrix, maximum_matrix, available_vector = validate_system(
            allocation, maximum, available, process_count, resource_count
        )
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid Banker's Algorithm input: %s", error)
        raise
    process_total = len(allocation_matrix)
    resource_total = len(available_vector)
    need_matrix = _calculate_need(allocation_matrix, maximum_matrix)
    work = available_vector.copy()
    finished = [False] * process_total
    safe_sequence: list[str] = []
    trace: list[dict[str, object]] = []

    while len(safe_sequence) < process_total:
        progress = False
        for process_index in range(process_total):
            if finished[process_index]:
                continue
            if not _can_finish(need_matrix[process_index], work):
                continue

            work_before = work.copy()
            work = [
                work[resource_index] + allocation_matrix[process_index][resource_index]
                for resource_index in range(resource_total)
            ]
            finished[process_index] = True
            process_name = f"P{process_index}"
            safe_sequence.append(process_name)
            trace.append(
                {
                    "step": len(trace) + 1,
                    "process": process_name,
                    "need": need_matrix[process_index].copy(),
                    "work_before": work_before,
                    "work_after": work.copy(),
                    "status": "CAN FINISH",
                    "message": f"{process_name} can finish; release its allocated resources",
                }
            )
            progress = True

        if progress:
            continue

        unfinished = [f"P{index}" for index, is_finished in enumerate(finished) if not is_finished]
        trace.append(
            {
                "step": len(trace) + 1,
                "process": "-",
                "need": "-",
                "work_before": work.copy(),
                "work_after": work.copy(),
                "status": "BLOCKED",
                "message": "No unfinished process has Need <= Work; safe sequence cannot continue",
                "blocked_processes": unfinished,
            }
        )
        break

    is_safe = len(safe_sequence) == process_total
    unfinished_processes = [f"P{index}" for index, is_finished in enumerate(finished) if not is_finished]
    system_state = "SAFE" if is_safe else "UNSAFE"
    result = {
        "is_safe": is_safe,
        "safe": is_safe,
        "system_state": system_state,
        "deadlock_confirmed": False,
        "deadlock_status": (
            "No deadlock is confirmed by the safety check"
            if is_safe
            else "Unsafe state; current deadlock is not confirmed by this safety check"
        ),
        "process_count": process_total,
        "resource_count": resource_total,
        "allocation": allocation_matrix,
        "maximum": maximum_matrix,
        "need": need_matrix,
        "available": available_vector,
        "final_work": work,
        "safe_sequence": safe_sequence,
        "unfinished_processes": unfinished_processes,
        "trace": trace,
        "steps": trace,
    }
    LOGGER.info("Deadlock simulation completed: %s", system_state)
    return result


def _dataset_entry(data: dict[str, Any], index: int) -> dict[str, object]:
    if not isinstance(data, dict):
        raise ValueError(f"dataset {index} must be a JSON object")
    required = {"number_of_processes", "number_of_resources", "available", "maximum", "allocation"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"dataset {index} is missing: {', '.join(sorted(missing))}")
    name = data.get("name", f"dataset-{index}")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"dataset {index} name must be a non-empty string")
    process_count = data["number_of_processes"]
    resource_count = data["number_of_resources"]
    allocation, maximum, available = validate_system(
        data["allocation"], data["maximum"], data["available"], process_count, resource_count
    )
    return {
        "name": name,
        "number_of_processes": process_count,
        "number_of_resources": resource_count,
        "available": available,
        "maximum": maximum,
        "allocation": allocation,
    }


def load_deadlock_datasets(path: str | Path) -> list[dict[str, object]]:
    """Load one or more deadlock scenarios from JSON."""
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
    LOGGER.info("Dataset loaded: %s (%d deadlock scenarios)", json_path, len(datasets))
    return datasets


def _read_matrix(process_count: int, resource_count: int, name: str) -> list[list[int]]:
    print(f"Enter {name} matrix rows as {resource_count} space-separated values:")
    matrix = []
    for process_index in range(process_count):
        raw_values = input(f"P{process_index}: ").strip().split()
        try:
            row = [int(value) for value in raw_values]
        except ValueError as error:
            raise ValueError(f"{name} row P{process_index} must contain integers") from error
        matrix.append(row)
    return matrix


def read_manual_input() -> dict[str, object]:
    """Read one deadlock scenario from the terminal."""
    try:
        process_count = int(input("Number of processes: ").strip())
        resource_count = int(input("Number of resource types: ").strip())
    except ValueError as error:
        raise ValueError("process and resource counts must be integers") from error
    if not _is_integer(process_count) or process_count <= 0:
        raise ValueError("number of processes must be a positive integer")
    if not _is_integer(resource_count) or resource_count <= 0:
        raise ValueError("number of resource types must be a positive integer")

    try:
        available = [int(value) for value in input("Available resources: ").strip().split()]
    except ValueError as error:
        raise ValueError("available resources must contain integers") from error
    maximum = _read_matrix(process_count, resource_count, "maximum")
    allocation = _read_matrix(process_count, resource_count, "allocation")
    allocation, maximum, available = validate_system(
        allocation, maximum, available, process_count, resource_count
    )
    return {
        "name": "manual-input",
        "number_of_processes": process_count,
        "number_of_resources": resource_count,
        "available": available,
        "maximum": maximum,
        "allocation": allocation,
    }


def _table(rows: list[dict[str, object]], headers: str = "keys") -> str:
    if tabulate is None:
        raise RuntimeError("tabulate is required for table output; install requirements.txt")
    return tabulate(rows, headers=headers, tablefmt="grid")


def _matrix_table(matrix: list[list[int]], resource_count: int) -> str:
    rows = [{"Process": f"P{index}", **{f"R{resource + 1}": value for resource, value in enumerate(row)}} for index, row in enumerate(matrix)]
    return _table(rows)


def format_result(result: dict[str, object]) -> str:
    """Format matrices, safety steps, sequence, and final system state."""
    resource_count = result["resource_count"]
    output = [
        f"System state: {result['system_state']}",
        f"Deadlock status: {result['deadlock_status']}",
        "\nAllocation matrix:\n" + _matrix_table(result["allocation"], resource_count),
        "\nMaximum matrix:\n" + _matrix_table(result["maximum"], resource_count),
        "\nNeed matrix (Maximum - Allocation):\n" + _matrix_table(result["need"], resource_count),
        "\nAvailable resources:\n" + _table([{"Resource": f"R{index + 1}", "Units": value} for index, value in enumerate(result["available"])]),
    ]
    steps = []
    for step in result["trace"]:
        steps.append(
            {
                "Step": step["step"],
                "Process": step["process"],
                "Need": step["need"],
                "Work before": step["work_before"],
                "Work after": step["work_after"],
                "Status": step["status"],
            }
        )
    output.append("\nSafety algorithm trace:\n" + _table(steps))
    sequence = " -> ".join(result["safe_sequence"]) if result["safe_sequence"] else "None"
    output.append(f"\nSafe sequence: {sequence}")
    output.append(f"Final Work vector: {result['final_work']}")
    return "\n".join(output)


def _run_cli(args: argparse.Namespace) -> None:
    datasets = load_deadlock_datasets(args.json) if args.json else [read_manual_input()]
    for dataset in datasets:
        print(f"\nDataset: {dataset['name']}")
        result = bankers_algorithm(
            dataset["allocation"],
            dataset["maximum"],
            dataset["available"],
            dataset["number_of_processes"],
            dataset["number_of_resources"],
        )
        print(format_result(result))


def main() -> None:
    parser = argparse.ArgumentParser(description="Banker's Algorithm deadlock simulator")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--json", type=Path, help="load deadlock scenarios from JSON")
    source.add_argument("--manual", action="store_true", help="read one scenario interactively")
    args = parser.parse_args()
    try:
        _run_cli(args)
    except (OSError, TypeError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

