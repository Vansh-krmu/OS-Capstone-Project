#!/usr/bin/env python3
"""Integrated terminal entry point for the OS Resource Management Simulator."""

from __future__ import annotations

import json
import logging
import argparse
import unittest
from datetime import datetime
from pathlib import Path
from typing import Callable

from modules import deadlock, memory, reporting, scheduling, storage


PROJECT_ROOT = Path(__file__).resolve().parent
DATASETS_DIR = PROJECT_ROOT / "datasets"
RESULTS_DIR = PROJECT_ROOT / "output" / "results"
CHARTS_DIR = PROJECT_ROOT / "output" / "charts"
LOG_FILE = PROJECT_ROOT / "logs" / "activity.log"
LOGGER = logging.getLogger("os_simulator")


def configure_logging() -> None:
    """Configure activity logging once for the application session."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if LOGGER.handlers:
        return
    LOGGER.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setFormatter(formatter)
    LOGGER.addHandler(file_handler)


def print_heading(title: str) -> None:
    print("\n" + "=" * 72)
    print(f"{title:^72}")
    print("=" * 72)


def display_menu() -> None:
    print_heading("OS RESOURCE MANAGEMENT SIMULATOR")
    print("[1] CPU Scheduling")
    print("[2] Memory Management")
    print("[3] Deadlock Management")
    print("[4] Disk Scheduling")
    print("[5] Generate Analysis Report")
    print("[6] View Activity Logs")
    print("[7] Run All Sample Simulations")
    print("[0] Exit")


def _read_menu_choice(prompt: str, valid_choices: set[str]) -> str:
    choice = input(prompt).strip()
    if choice not in valid_choices:
        raise ValueError(f"invalid choice '{choice}'. Choose one of: {', '.join(sorted(valid_choices))}")
    return choice


def _select_dataset(datasets: list[dict[str, object]]) -> dict[str, object]:
    if not datasets:
        raise ValueError("no sample datasets are available")
    print("\nAvailable sample datasets:")
    for index, dataset in enumerate(datasets, start=1):
        print(f"[{index}] {dataset.get('name', f'dataset-{index}')}")
    try:
        choice = int(input("Select dataset number: ").strip())
    except ValueError as error:
        raise ValueError("dataset selection must be an integer") from error
    if not 1 <= choice <= len(datasets):
        raise ValueError(f"dataset selection must be between 1 and {len(datasets)}")
    return datasets[choice - 1]


def _read_positive_integer(prompt: str) -> int:
    try:
        value = int(input(prompt).strip())
    except ValueError as error:
        raise ValueError("value must be an integer") from error
    if value <= 0:
        raise ValueError("value must be positive")
    return value


def _save_simulation_record(
    category: str, dataset_name: str, results: list[dict[str, object]]
) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "record_type": "simulation",
        "category": category,
        "dataset": dataset_name,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "results": results,
    }
    filename = f"simulation_{category}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"
    result_path = RESULTS_DIR / filename
    result_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    LOGGER.info("Saved %s simulation results to %s", category, result_path)
    return result_path


def _load_saved_records() -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    if not RESULTS_DIR.exists():
        return records
    for path in sorted(RESULTS_DIR.glob("simulation_*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            LOGGER.warning("Could not load result file %s: %s", path, error)
            continue
        if isinstance(data, dict) and data.get("record_type") == "simulation":
            records.append(data)
    return records


def _print_results(category: str, results: list[dict[str, object]]) -> None:
    for result in results:
        if category == "cpu_scheduling":
            print(f"\n{result['algorithm']}\n{scheduling.format_result(result)}")
        elif category == "memory_management":
            print(f"\n{result['algorithm']}\n{memory.format_result(result)}")
        elif category == "deadlock_management":
            print(deadlock.format_result(result))
        elif category == "disk_scheduling":
            print(f"\n{result['algorithm']}\n{storage.format_result(result)}")

    if category == "cpu_scheduling":
        print("\nAlgorithm comparison:\n" + _cpu_comparison(results))
    elif category == "memory_management":
        print("\nAlgorithm comparison:\n" + memory.format_comparison(results))
    elif category == "disk_scheduling":
        print("\nAlgorithm comparison:\n" + storage.format_comparison(results))


def _cpu_comparison(results: list[dict[str, object]]) -> str:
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
    try:
        from tabulate import tabulate
    except ImportError as error:
        raise RuntimeError("tabulate is required; install requirements.txt") from error
    return tabulate(rows, headers="keys", tablefmt="grid")


def _run_and_save(
    category: str,
    dataset_name: str,
    results: list[dict[str, object]],
    show_details: bool = True,
) -> None:
    result_path = _save_simulation_record(category, dataset_name, results)
    if show_details:
        _print_results(category, results)
    print(f"\nResults saved to: {result_path}")


def _cpu_results(processes: list[scheduling.Process], quantum: int) -> list[dict[str, object]]:
    return [
        scheduling.fcfs(processes),
        scheduling.sjf_non_preemptive(processes),
        scheduling.round_robin(processes, quantum),
    ]


def _cpu_submenu() -> None:
    while True:
        print_heading("CPU SCHEDULING")
        print("[1] Run using a sample dataset")
        print("[2] Enter custom input")
        print("[0] Return to main menu")
        choice = _read_menu_choice("Select an option: ", {"0", "1", "2"})
        if choice == "0":
            return
        if choice == "1":
            processes = scheduling.load_processes_from_json(DATASETS_DIR / "processes.json")
            quantum = 2
            _run_and_save("cpu_scheduling", "processes.json (quantum=2)", _cpu_results(processes, quantum))
        else:
            processes = scheduling.read_manual_processes()
            quantum = _read_positive_integer("Round Robin time quantum: ")
            _run_and_save("cpu_scheduling", "manual-input", _cpu_results(processes, quantum))


def _memory_submenu() -> None:
    while True:
        print_heading("MEMORY MANAGEMENT")
        print("[1] Run using a sample dataset")
        print("[2] Enter custom input")
        print("[0] Return to main menu")
        choice = _read_menu_choice("Select an option: ", {"0", "1", "2"})
        if choice == "0":
            return
        if choice == "1":
            dataset = _select_dataset(memory.load_memory_datasets(DATASETS_DIR / "memory.json"))
        else:
            reference_string, frame_count = memory.read_manual_input()
            dataset = {
                "name": "manual-input",
                "reference_string": reference_string,
                "frame_count": frame_count,
            }
        results = memory.compare_algorithms(dataset["reference_string"], dataset["frame_count"])
        _run_and_save("memory_management", str(dataset["name"]), results)


def _deadlock_submenu() -> None:
    while True:
        print_heading("DEADLOCK MANAGEMENT")
        print("[1] Run using a sample dataset")
        print("[2] Enter custom input")
        print("[0] Return to main menu")
        choice = _read_menu_choice("Select an option: ", {"0", "1", "2"})
        if choice == "0":
            return
        if choice == "1":
            dataset = _select_dataset(deadlock.load_deadlock_datasets(DATASETS_DIR / "deadlock.json"))
        else:
            dataset = deadlock.read_manual_input()
        result = deadlock.bankers_algorithm(
            dataset["allocation"],
            dataset["maximum"],
            dataset["available"],
            dataset["number_of_processes"],
            dataset["number_of_resources"],
        )
        _run_and_save("deadlock_management", str(dataset["name"]), [result])


def _disk_submenu() -> None:
    while True:
        print_heading("DISK SCHEDULING")
        print("[1] Run using a sample dataset")
        print("[2] Enter custom input")
        print("[0] Return to main menu")
        choice = _read_menu_choice("Select an option: ", {"0", "1", "2"})
        if choice == "0":
            return
        if choice == "1":
            dataset = _select_dataset(storage.load_disk_datasets(DATASETS_DIR / "disk.json"))
        else:
            dataset = storage.read_manual_input()
        results = storage.compare_algorithms(
            dataset["request_queue"], dataset["initial_head"], dataset["max_cylinder"]
        )
        _run_and_save("disk_scheduling", str(dataset["name"]), results)


def _run_all_samples() -> None:
    print_heading("RUNNING ALL SAMPLE SIMULATIONS")
    processes = scheduling.load_processes_from_json(DATASETS_DIR / "processes.json")
    _run_and_save(
        "cpu_scheduling", "processes.json (quantum=2)", _cpu_results(processes, 2), show_details=False
    )

    for dataset in memory.load_memory_datasets(DATASETS_DIR / "memory.json"):
        results = memory.compare_algorithms(dataset["reference_string"], dataset["frame_count"])
        _run_and_save("memory_management", str(dataset["name"]), results, show_details=False)

    for dataset in deadlock.load_deadlock_datasets(DATASETS_DIR / "deadlock.json"):
        result = deadlock.bankers_algorithm(
            dataset["allocation"], dataset["maximum"], dataset["available"],
            dataset["number_of_processes"], dataset["number_of_resources"],
        )
        _run_and_save("deadlock_management", str(dataset["name"]), [result], show_details=False)

    for dataset in storage.load_disk_datasets(DATASETS_DIR / "disk.json"):
        results = storage.compare_algorithms(
            dataset["request_queue"], dataset["initial_head"], dataset["max_cylinder"]
        )
        _run_and_save("disk_scheduling", str(dataset["name"]), results, show_details=False)
    print("All sample simulations completed.")


def _generate_analysis_report() -> None:
    records = _load_saved_records()
    if not records:
        print("No saved simulation results are available. Run a simulation first.")
        return
    report_path = reporting.generate_report(records, RESULTS_DIR, CHARTS_DIR)
    LOGGER.info("Generated analysis report %s and charts in %s", report_path, CHARTS_DIR)
    print(f"Analysis report saved to: {report_path}")
    print(f"Charts saved to: {CHARTS_DIR}")
    print(f"Comparison tables saved to: {RESULTS_DIR}")


def _view_activity_logs() -> None:
    print_heading("ACTIVITY LOGS")
    if not LOG_FILE.exists():
        print("No activity log has been created yet.")
        return
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    print("\n".join(lines[-50:]) if lines else "Activity log is empty.")


def main() -> None:
    """Run the integrated simulator until the user selects Exit."""
    configure_logging()
    LOGGER.info("Simulator started")
    while True:
        display_menu()
        try:
            choice = _read_menu_choice(
                "Select an option: ", {"0", "1", "2", "3", "4", "5", "6", "7"}
            )
        except ValueError as error:
            LOGGER.warning("Invalid main menu choice: %s", error)
            print(f"\n{error}")
            continue
        LOGGER.info("Selected main menu option %s", choice)
        if choice == "0":
            LOGGER.info("Simulator stopped by user")
            print("Goodbye.")
            return
        handlers: dict[str, Callable[[], None]] = {
            "1": _cpu_submenu,
            "2": _memory_submenu,
            "3": _deadlock_submenu,
            "4": _disk_submenu,
            "5": _generate_analysis_report,
            "6": _view_activity_logs,
            "7": _run_all_samples,
        }
        try:
            handlers[choice]()
        except (OSError, TypeError, ValueError, RuntimeError, json.JSONDecodeError) as error:
            LOGGER.warning("Recoverable menu operation error: %s", error)
            print(f"\nUnable to complete that operation: {error}")
            print("Returning to the main menu.")


def _run_tests() -> bool:
    """Run the repository's unittest suite and return its success status."""
    suite = unittest.defaultTestLoader.discover(str(PROJECT_ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return result.wasSuccessful()


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="OS Resource Management Simulator command-line options"
    )
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument("--demo", action="store_true", help="run all sample simulations")
    commands.add_argument("--test", action="store_true", help="run automated unit tests")
    commands.add_argument("--report", action="store_true", help="generate reports from saved results")
    return parser.parse_args()


def cli_main() -> int:
    """Dispatch command-line modes or start the interactive application."""
    arguments = _parse_arguments()
    configure_logging()
    try:
        if arguments.test:
            success = _run_tests()
            LOGGER.info("Simulator shutdown after test command")
            return 0 if success else 1
        if arguments.demo:
            _run_all_samples()
            LOGGER.info("Simulator shutdown after demo command")
            return 0
        if arguments.report:
            _generate_analysis_report()
            LOGGER.info("Simulator shutdown after report command")
            return 0
        main()
        return 0
    except (EOFError, KeyboardInterrupt):
        LOGGER.info("Simulator interrupted by user")
        print("\nSimulator closed.")
        return 130
    except (OSError, TypeError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        LOGGER.exception("Simulator stopped after an unexpected error")
        print(f"\nSimulator error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(cli_main())

