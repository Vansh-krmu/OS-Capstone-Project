"""Page replacement algorithms and terminal-facing helpers.

FIFO and LRU are implemented with basic Python lists and dictionaries so the
state changes remain visible to students studying the algorithms. Algorithm
functions return plain dictionaries and do not read input or print output.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Iterable

try:
    from tabulate import tabulate
except ImportError:  # Keep the algorithm functions importable before installation.
    tabulate = None

LOGGER = logging.getLogger("os_simulator")


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_memory_input(reference_string: Iterable[int], frame_count: int) -> list[int]:
    """Validate memory input and return a copy of the reference string."""
    if not _is_integer(frame_count) or frame_count <= 0:
        raise ValueError("frame_count must be a positive integer")

    references = list(reference_string)
    if not references:
        raise ValueError("reference_string must contain at least one page number")
    for page in references:
        if not _is_integer(page) or page < 0:
            raise ValueError("page numbers must be non-negative integers")
    return references


def _new_result(
    algorithm: str,
    reference_string: list[int],
    frame_count: int,
    trace: list[dict[str, object]],
    page_faults: int,
    page_hits: int,
) -> dict[str, object]:
    total_references = len(reference_string)
    return {
        "algorithm": algorithm,
        "reference_string": reference_string,
        "frame_count": frame_count,
        "trace": trace,
        "total_page_faults": page_faults,
        "total_page_hits": page_hits,
        "page_fault_rate": page_faults / total_references,
        "page_hit_rate": page_hits / total_references,
    }


def _record_step(
    trace: list[dict[str, object]],
    step: int,
    requested_page: int,
    frames: list[int | None],
    hit: bool,
    replaced_page: int | None,
) -> None:
    trace.append(
        {
            "step": step,
            "requested_page": requested_page,
            "frames": frames.copy(),
            "status": "HIT" if hit else "FAULT",
            "replaced_page": replaced_page,
        }
    )


def fifo_page_replacement(reference_string: list[int], frame_count: int) -> dict[str, object]:
    """Simulate First In First Out page replacement."""
    LOGGER.info("Memory algorithm selected: FIFO")
    try:
        references = validate_memory_input(reference_string, frame_count)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid FIFO input: %s", error)
        raise
    frames: list[int | None] = [None] * frame_count
    next_frame = 0
    page_faults = 0
    page_hits = 0
    trace: list[dict[str, object]] = []

    for step, page in enumerate(references, start=1):
        if page in frames:
            page_hits += 1
            _record_step(trace, step, page, frames, True, None)
            continue

        page_faults += 1
        replaced_page = frames[next_frame]
        frames[next_frame] = page
        next_frame = (next_frame + 1) % frame_count
        _record_step(trace, step, page, frames, False, replaced_page)

    result = _new_result("FIFO", references, frame_count, trace, page_faults, page_hits)
    LOGGER.info("Memory simulation completed: FIFO")
    return result


def lru_page_replacement(reference_string: list[int], frame_count: int) -> dict[str, object]:
    """Simulate Least Recently Used page replacement."""
    LOGGER.info("Memory algorithm selected: LRU")
    try:
        references = validate_memory_input(reference_string, frame_count)
    except (TypeError, ValueError) as error:
        LOGGER.warning("Invalid LRU input: %s", error)
        raise
    frames: list[int | None] = [None] * frame_count
    last_used: dict[int, int] = {}
    page_faults = 0
    page_hits = 0
    trace: list[dict[str, object]] = []

    for step, page in enumerate(references, start=1):
        if page in frames:
            page_hits += 1
            last_used[page] = step
            _record_step(trace, step, page, frames, True, None)
            continue

        page_faults += 1
        empty_slot = next((index for index, value in enumerate(frames) if value is None), None)
        if empty_slot is not None:
            replacement_slot = empty_slot
        else:
            replacement_slot = min(
                range(frame_count), key=lambda index: (last_used[frames[index]], index)  # type: ignore[index]
            )
        replaced_page = frames[replacement_slot]
        frames[replacement_slot] = page
        last_used[page] = step
        _record_step(trace, step, page, frames, False, replaced_page)

    result = _new_result("LRU", references, frame_count, trace, page_faults, page_hits)
    LOGGER.info("Memory simulation completed: LRU")
    return result


def _dataset_entry(data: dict[str, Any], index: int) -> dict[str, object]:
    if not isinstance(data, dict):
        raise ValueError(f"dataset {index} must be a JSON object")
    if "reference_string" not in data:
        raise ValueError(f"dataset {index} is missing 'reference_string'")
    if "frame_count" not in data:
        raise ValueError(f"dataset {index} is missing 'frame_count'")
    name = data.get("name", f"dataset-{index}")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"dataset {index} name must be a non-empty string")
    references = validate_memory_input(data["reference_string"], data["frame_count"])
    return {"name": name, "reference_string": references, "frame_count": data["frame_count"]}


def load_memory_datasets(path: str | Path) -> list[dict[str, object]]:
    """Load one or more memory datasets from JSON."""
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
    LOGGER.info("Dataset loaded: %s (%d memory scenarios)", json_path, len(datasets))
    return datasets


def read_manual_input() -> tuple[list[int], int]:
    """Read a page reference string and frame count from the terminal."""
    raw_reference = input("Page reference string (space or comma separated): ").strip()
    if not raw_reference:
        raise ValueError("reference string cannot be empty")
    try:
        reference_string = [int(value) for value in raw_reference.replace(",", " ").split()]
    except ValueError as error:
        raise ValueError("reference string must contain only integer page numbers") from error
    try:
        frame_count = int(input("Number of memory frames: ").strip())
    except ValueError as error:
        raise ValueError("frame count must be an integer") from error
    return validate_memory_input(reference_string, frame_count), frame_count


def compare_algorithms(reference_string: list[int], frame_count: int) -> list[dict[str, object]]:
    """Run FIFO and LRU against the same validated input."""
    references = validate_memory_input(reference_string, frame_count)
    return [
        fifo_page_replacement(references, frame_count),
        lru_page_replacement(references, frame_count),
    ]


def _table(rows: list[dict[str, object]]) -> str:
    if tabulate is None:
        raise RuntimeError("tabulate is required for table output; install requirements.txt")
    return tabulate(rows, headers="keys", tablefmt="grid")


def format_trace(result: dict[str, object]) -> str:
    """Format a step-by-step trace for terminal display."""
    rows = []
    for step in result["trace"]:  # type: ignore[union-attr]
        rows.append(
            {
                "Step": step["step"],
                "Requested page": step["requested_page"],
                "Frames": step["frames"],
                "Result": step["status"],
                "Replaced page": step["replaced_page"] if step["replaced_page"] is not None else "-",
            }
        )
    return _table(rows)


def format_result(result: dict[str, object], include_trace: bool = True) -> str:
    """Format summary metrics and optionally the full execution trace."""
    summary = [
        {
            "Algorithm": result["algorithm"],
            "Page faults": result["total_page_faults"],
            "Page hits": result["total_page_hits"],
            "Fault rate": f"{result['page_fault_rate']:.2%}",
            "Hit rate": f"{result['page_hit_rate']:.2%}",
        }
    ]
    output = _table(summary)
    if include_trace:
        output += "\n\nExecution trace:\n" + format_trace(result)
    return output


def format_comparison(results: Iterable[dict[str, object]]) -> str:
    """Format a FIFO/LRU comparison table."""
    rows = [
        {
            "Algorithm": result["algorithm"],
            "Page faults": result["total_page_faults"],
            "Page hits": result["total_page_hits"],
            "Fault rate": f"{result['page_fault_rate']:.2%}",
            "Hit rate": f"{result['page_hit_rate']:.2%}",
        }
        for result in results
    ]
    if not rows:
        raise ValueError("at least one result is required for comparison")
    return _table(rows)


def _run_cli(args: argparse.Namespace) -> None:
    if args.json:
        datasets = load_memory_datasets(args.json)
    else:
        references, frame_count = read_manual_input()
        datasets = [{"name": "manual-input", "reference_string": references, "frame_count": frame_count}]

    for dataset in datasets:
        print(f"\nDataset: {dataset['name']}")
        results = compare_algorithms(dataset["reference_string"], dataset["frame_count"])
        for result in results:
            print(f"\n{result['algorithm']}\n{format_result(result)}")
        print("\nAlgorithm comparison:\n" + format_comparison(results))


def main() -> None:
    parser = argparse.ArgumentParser(description="Page replacement simulator")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--json", type=Path, help="load memory datasets from JSON")
    source.add_argument("--manual", action="store_true", help="read one dataset interactively")
    args = parser.parse_args()
    try:
        _run_cli(args)
    except (OSError, TypeError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

