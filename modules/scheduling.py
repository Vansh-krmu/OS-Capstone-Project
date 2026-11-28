"""CPU scheduling algorithms and terminal-facing helpers.

The scheduling functions operate on :class:`Process` objects and return plain
dictionaries. Input parsing and table rendering are kept below the algorithm
code so the algorithms can be tested independently.
"""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

try:
    from tabulate import tabulate
except ImportError:  # Keep algorithm functions importable before dependencies install.
    tabulate = None

LOGGER = logging.getLogger("os_simulator")


@dataclass(frozen=True)
class Process:
    """Input record for a CPU scheduling process."""

    process_id: str
    arrival_time: int
    burst_time: int

    def __post_init__(self) -> None:
        if not isinstance(self.process_id, str) or not self.process_id.strip():
            raise ValueError("process_id must be a non-empty string")
        if not _is_non_negative_integer(self.arrival_time):
            raise ValueError("arrival_time must be a non-negative integer")
        if not _is_positive_integer(self.burst_time):
            raise ValueError("burst_time must be a positive integer")


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_non_negative_integer(value: object) -> bool:
    return _is_integer(value) and value >= 0


def _is_positive_integer(value: object) -> bool:
    return _is_integer(value) and value > 0


def validate_processes(processes: Iterable[Process]) -> list[Process]:
    """Validate and copy processes while preserving their input order."""
    process_list = list(processes)
    if not process_list:
        raise ValueError("at least one process is required")

    seen_ids: set[str] = set()
    for process in process_list:
        if not isinstance(process, Process):
            raise TypeError("processes must contain only Process objects")
        if process.process_id in seen_ids:
            raise ValueError(f"duplicate process ID: {process.process_id}")
        seen_ids.add(process.process_id)
    return process_list


def _new_result(
    algorithm: str,
    processes: list[Process],
    metrics: list[dict[str, int | str]],
    trace: list[dict[str, int | str]],
) -> dict[str, object]:
    """Build the common result shape used by all scheduling algorithms."""
    averages = {
        "average_waiting_time": sum(row["waiting_time"] for row in metrics) / len(metrics),
        "average_turnaround_time": sum(row["turnaround_time"] for row in metrics) / len(metrics),
        "average_response_time": sum(row["response_time"] for row in metrics) / len(metrics),
    }
    return {
        "algorithm": algorithm,
        "processes": metrics,
        "metrics": metrics,
        "trace": trace,
        "averages": averages,
        "input": [asdict(process) for process in processes],
    }


def _record_segment(
    trace: list[dict[str, int | str]], process_id: str, start_time: int, end_time: int
) -> None:
    """Append a non-empty execution segment, merging adjacent idle time."""
    if end_time <= start_time:
        return
    if trace and trace[-1]["process_id"] == process_id and trace[-1]["end_time"] == start_time:
        trace[-1]["end_time"] = end_time
        trace[-1]["duration"] = end_time - trace[-1]["start_time"]
        return
    trace.append(
        {
            "process_id": process_id,
            "start_time": start_time,
            "end_time": end_time,
            "duration": end_time - start_time,
        }
    )


def _metrics(
    process: Process, completion_time: int, response_time: int
) -> dict[str, int | str]:
    turnaround_time = completion_time - process.arrival_time
    return {
        "process_id": process.process_id,
        "arrival_time": process.arrival_time,
        "burst_time": process.burst_time,
        "completion_time": completion_time,
        "waiting_time": turnaround_time - process.burst_time,
        "turnaround_time": turnaround_time,
        "response_time": response_time,
    }


def fcfs(processes: list[Process]) -> dict[str, object]:
    """Schedule processes using First Come First Served."""
    LOGGER.info("CPU scheduling algorithm selected: FCFS")
    try:
        process_list = validate_processes(processes)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid FCFS input: %s", error)
        raise
    ordered = sorted(enumerate(process_list), key=lambda item: (item[1].arrival_time, item[0]))
    current_time = 0
    trace: list[dict[str, int | str]] = []
    metrics_by_index: dict[int, dict[str, int | str]] = {}

    for original_index, process in ordered:
        if current_time < process.arrival_time:
            _record_segment(trace, "IDLE", current_time, process.arrival_time)
            current_time = process.arrival_time
        start_time = current_time
        current_time += process.burst_time
        _record_segment(trace, process.process_id, start_time, current_time)
        metrics_by_index[original_index] = _metrics(process, current_time, start_time - process.arrival_time)

    metrics = [metrics_by_index[index] for index in range(len(process_list))]
    result = _new_result("FCFS", process_list, metrics, trace)
    LOGGER.info("CPU scheduling simulation completed: FCFS")
    return result


def sjf_non_preemptive(processes: list[Process]) -> dict[str, object]:
    """Schedule processes using non-preemptive Shortest Job First."""
    LOGGER.info("CPU scheduling algorithm selected: SJF (Non-preemptive)")
    try:
        process_list = validate_processes(processes)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid SJF input: %s", error)
        raise
    remaining = list(enumerate(process_list))
    current_time = 0
    trace: list[dict[str, int | str]] = []
    metrics_by_index: dict[int, dict[str, int | str]] = {}

    while remaining:
        ready = [item for item in remaining if item[1].arrival_time <= current_time]
        if not ready:
            next_arrival = min(process.arrival_time for _, process in remaining)
            _record_segment(trace, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            ready = [item for item in remaining if item[1].arrival_time <= current_time]

        original_index, process = min(
            ready, key=lambda item: (item[1].burst_time, item[1].arrival_time, item[0])
        )
        remaining.remove((original_index, process))
        start_time = current_time
        current_time += process.burst_time
        _record_segment(trace, process.process_id, start_time, current_time)
        metrics_by_index[original_index] = _metrics(process, current_time, start_time - process.arrival_time)

    metrics = [metrics_by_index[index] for index in range(len(process_list))]
    result = _new_result("SJF (Non-preemptive)", process_list, metrics, trace)
    LOGGER.info("CPU scheduling simulation completed: SJF (Non-preemptive)")
    return result


def round_robin(processes: list[Process], quantum: int) -> dict[str, object]:
    """Schedule processes with Round Robin and a positive time quantum.

    Arrivals at a slice boundary enter the ready queue before the sliced
    process is requeued. This makes the queue order deterministic.
    """
    LOGGER.info("CPU scheduling algorithm selected: Round Robin")
    try:
        process_list = validate_processes(processes)
        if not _is_positive_integer(quantum):
            raise ValueError("quantum must be a positive integer")
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid Round Robin input: %s", error)
        raise

    ordered = sorted(enumerate(process_list), key=lambda item: (item[1].arrival_time, item[0]))
    remaining_time = {index: process.burst_time for index, process in enumerate(process_list)}
    first_start: dict[int, int] = {}
    completion: dict[int, int] = {}
    ready_queue: list[int] = []
    next_arrival = 0
    current_time = 0
    trace: list[dict[str, int | str]] = []

    while len(completion) < len(process_list):
        while next_arrival < len(ordered) and ordered[next_arrival][1].arrival_time <= current_time:
            ready_queue.append(ordered[next_arrival][0])
            next_arrival += 1

        if not ready_queue:
            next_time = ordered[next_arrival][1].arrival_time
            _record_segment(trace, "IDLE", current_time, next_time)
            current_time = next_time
            continue

        index = ready_queue.pop(0)
        process = process_list[index]
        start_time = current_time
        first_start.setdefault(index, start_time)
        run_time = min(quantum, remaining_time[index])
        current_time += run_time
        remaining_time[index] -= run_time
        _record_segment(trace, process.process_id, start_time, current_time)

        while next_arrival < len(ordered) and ordered[next_arrival][1].arrival_time <= current_time:
            ready_queue.append(ordered[next_arrival][0])
            next_arrival += 1
        if remaining_time[index] > 0:
            ready_queue.append(index)
        else:
            completion[index] = current_time

    metrics = [
        _metrics(process, completion[index], first_start[index] - process.arrival_time)
        for index, process in enumerate(process_list)
    ]
    result = _new_result("Round Robin", process_list, metrics, trace)
    LOGGER.info("CPU scheduling simulation completed: Round Robin")
    return result


def process_from_dict(data: dict[str, Any]) -> Process:
    """Create a validated process from a JSON object."""
    if not isinstance(data, dict):
        raise ValueError("each process entry must be a JSON object")
    required = {"process_id", "arrival_time", "burst_time"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"process entry is missing: {', '.join(sorted(missing))}")
    return Process(data["process_id"], data["arrival_time"], data["burst_time"])


def load_processes_from_json(path: str | Path) -> list[Process]:
    """Load processes from either a JSON list or ``{"processes": [...]}``."""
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

    entries = data.get("processes") if isinstance(data, dict) else data
    if not isinstance(entries, list):
        raise ValueError("dataset must contain a JSON list or a 'processes' list")
    processes = validate_processes(process_from_dict(entry) for entry in entries)
    LOGGER.info("Dataset loaded: %s (%d processes)", json_path, len(processes))
    return processes


def read_manual_processes() -> list[Process]:
    """Read process rows from the terminal."""
    try:
        count = int(input("Number of processes: ").strip())
    except ValueError as error:
        raise ValueError("number of processes must be an integer") from error
    if not _is_positive_integer(count):
        raise ValueError("number of processes must be positive")

    processes: list[Process] = []
    for number in range(1, count + 1):
        process_id = input(f"Process {number} ID: ").strip()
        try:
            arrival = int(input(f"Process {number} arrival time: ").strip())
            burst = int(input(f"Process {number} burst time: ").strip())
        except ValueError as error:
            raise ValueError("arrival and burst times must be integers") from error
        processes.append(Process(process_id, arrival, burst))
    return validate_processes(processes)


def _table(rows: list[dict[str, object]], headers: str = "keys") -> str:
    if tabulate is None:
        raise RuntimeError("tabulate is required for table output; install requirements.txt")
    return tabulate(rows, headers=headers, tablefmt="grid")


def format_result(result: dict[str, object]) -> str:
    """Format per-process metrics, averages, and trace for terminal output."""
    metrics = result["metrics"]
    averages = result["averages"]
    trace = result["trace"]
    average_rows = [{key.replace("_", " ").title(): round(value, 2) for key, value in averages.items()}]
    trace_rows = [dict(segment) for segment in trace]  # type: ignore[arg-type]
    return "\n".join(
        [
            f"{result['algorithm']}\n",
            _table(metrics),  # type: ignore[arg-type]
            "\nAverages:\n" + _table(average_rows),
            "\nExecution trace:\n" + _table(trace_rows),
        ]
    )


def compare_algorithms(results: Iterable[dict[str, object]]) -> str:
    """Format an average-metric comparison table."""
    rows = []
    for result in results:
        averages = result["averages"]
        rows.append(
            {
                "Algorithm": result["algorithm"],
                "Average waiting": round(averages["average_waiting_time"], 2),
                "Average turnaround": round(averages["average_turnaround_time"], 2),
                "Average response": round(averages["average_response_time"], 2),
            }
        )
    if not rows:
        raise ValueError("at least one result is required for comparison")
    return _table(rows)


def _run_cli(args: argparse.Namespace) -> None:
    processes = load_processes_from_json(args.json) if args.json else read_manual_processes()
    if args.algorithm == "fcfs":
        results = [fcfs(processes)]
    elif args.algorithm == "sjf":
        results = [sjf_non_preemptive(processes)]
    elif args.algorithm == "rr":
        quantum = args.quantum
        if quantum is None:
            try:
                quantum = int(input("Round Robin time quantum: ").strip())
            except ValueError as error:
                raise ValueError("quantum must be an integer") from error
        results = [round_robin(processes, quantum)]
    else:
        results = [fcfs(processes), sjf_non_preemptive(processes)]
        quantum = 2 if args.quantum is None else args.quantum
        results.append(round_robin(processes, quantum))

    for result in results:
        print(format_result(result))
    if len(results) > 1:
        print("\nAlgorithm comparison:\n" + compare_algorithms(results))


def main() -> None:
    parser = argparse.ArgumentParser(description="CPU scheduling simulator")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--json", type=Path, help="load processes from a JSON dataset")
    source.add_argument("--manual", action="store_true", help="read processes interactively")
    parser.add_argument("--algorithm", choices=("fcfs", "sjf", "rr", "all"), default="all")
    parser.add_argument("--quantum", type=int, help="Round Robin time quantum")
    args = parser.parse_args()
    try:
        _run_cli(args)
    except (OSError, TypeError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

