"""Generate analytical charts, CSV tables, and Markdown observations.

The reporter consumes the structured records saved by :mod:`main`. It never
reimplements an algorithm or imports an algorithm module, so all metrics and
traces are taken from actual simulation results.
"""

from __future__ import annotations

import csv
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

LOGGER = logging.getLogger("os_simulator")


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")


def _records(results: dict[str, object] | list[dict[str, object]]) -> list[dict[str, object]]:
    if isinstance(results, dict):
        records = [results]
    else:
        records = list(results)
    if not records:
        raise ValueError("at least one simulation record is required")
    # Repeated demo runs can leave several records for the same scenario.
    # Keep the latest supplied record for each scenario while retaining every
    # distinct category and dataset represented in the saved results.
    latest: dict[tuple[str, str], dict[str, object]] = {}
    order: list[tuple[str, str]] = []
    for record in records:
        key = (str(record.get("category", "uncategorized")), str(record.get("dataset", "unknown")))
        if key not in latest:
            order.append(key)
        latest[key] = record
    return [latest[key] for key in order]


def _slug(value: object) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "_", str(value)).strip("_").lower()
    return text or "dataset"


def _result_summary(result: dict[str, object]) -> dict[str, object]:
    summary: dict[str, object] = {"algorithm": result.get("algorithm", "Unknown")}
    if "averages" in result:
        summary["averages"] = result["averages"]
    for key in (
        "total_page_faults",
        "total_page_hits",
        "page_fault_rate",
        "page_hit_rate",
        "total_head_movement",
        "average_head_movement_per_request",
        "system_state",
        "safe_sequence",
        "servicing_order",
    ):
        if key in result:
            summary[key] = result[key]
    return summary


def build_report(results: dict[str, object] | list[dict[str, object]]) -> dict[str, object]:
    """Build a JSON-serializable summary of the supplied simulation records."""
    records = _records(results)
    category_summary: dict[str, dict[str, object]] = {}
    for record in records:
        category = str(record.get("category", "uncategorized"))
        category_entry = category_summary.setdefault(category, {"runs": 0, "results": []})
        category_entry["runs"] = int(category_entry["runs"]) + 1
        category_entry["results"].append(
            {
                "dataset": record.get("dataset", "unknown"),
                "created_at": record.get("created_at"),
                "algorithms": [_result_summary(result) for result in record.get("results", [])],
            }
        )
    return {
        "report_type": "os_resource_management_analysis",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "simulation_count": len(records),
        "categories": category_summary,
    }


def _write_csv(path: Path, rows: list[dict[str, object]]) -> Path:
    if not rows:
        return path
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: json.dumps(value) if isinstance(value, (list, dict)) else value
                    for key, value in row.items()
                }
            )
    return path


def _cpu_rows(record: dict[str, object]) -> list[dict[str, object]]:
    rows = []
    for result in record.get("results", []):
        averages = result.get("averages", {})
        rows.append(
            {
                "dataset": record.get("dataset"),
                "algorithm": result.get("algorithm"),
                "average_waiting_time_units": averages.get("average_waiting_time"),
                "average_turnaround_time_units": averages.get("average_turnaround_time"),
                "average_response_time_units": averages.get("average_response_time"),
            }
        )
    return rows


def _memory_rows(record: dict[str, object]) -> list[dict[str, object]]:
    return [
        {
            "dataset": record.get("dataset"),
            "algorithm": result.get("algorithm"),
            "frame_count": result.get("frame_count"),
            "total_page_faults": result.get("total_page_faults"),
            "total_page_hits": result.get("total_page_hits"),
            "page_fault_rate": result.get("page_fault_rate"),
            "page_hit_rate": result.get("page_hit_rate"),
        }
        for result in record.get("results", [])
    ]


def _disk_rows(record: dict[str, object]) -> list[dict[str, object]]:
    return [
        {
            "dataset": record.get("dataset"),
            "algorithm": result.get("algorithm"),
            "initial_head": result.get("initial_head"),
            "max_cylinder": result.get("max_cylinder"),
            "servicing_order": result.get("servicing_order"),
            "total_head_movement_cylinders": result.get("total_head_movement"),
            "average_head_movement_cylinders": result.get("average_head_movement_per_request"),
        }
        for result in record.get("results", [])
    ]


def _deadlock_rows(record: dict[str, object]) -> list[dict[str, object]]:
    rows = []
    for result in record.get("results", []):
        allocation = result.get("allocation", [])
        maximum = result.get("maximum", [])
        need = result.get("need", [])
        for process_index, allocation_row in enumerate(allocation):
            rows.append(
                {
                    "dataset": record.get("dataset"),
                    "process": f"P{process_index}",
                    "system_state": result.get("system_state"),
                    "allocation": allocation_row,
                    "maximum": maximum[process_index],
                    "need": need[process_index],
                    "available": result.get("available"),
                }
            )
    return rows


def _write_comparison_tables(records: list[dict[str, object]], output_dir: Path) -> list[Path]:
    tables: list[Path] = []
    category_rows = {
        "cpu_scheduling": _cpu_rows,
        "memory_management": _memory_rows,
        "disk_scheduling": _disk_rows,
        "deadlock_management": _deadlock_rows,
    }
    for category, row_builder in category_rows.items():
        category_records = [record for record in records if record.get("category") == category]
        rows = [row for record in category_records for row in row_builder(record)]
        if rows:
            table_path = output_dir / f"{category}_comparison.csv"
            _write_csv(table_path, rows)
            tables.append(table_path)
    return tables


def _save_figure(figure: Any, output_dir: Path, filename: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    figure.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(figure)
    return path


def _algorithm_results(record: dict[str, object], names: set[str] | None = None) -> list[dict[str, object]]:
    results = record.get("results", [])
    if names is None:
        return list(results)
    return [result for result in results if result.get("algorithm") in names]


def _generate_cpu_charts(record: dict[str, object], output_dir: Path, suffix: str) -> list[Path]:
    results = _algorithm_results(record)
    charts: list[Path] = []
    if not results:
        return charts

    figure, axes = plt.subplots(len(results), 1, figsize=(12, max(4, len(results) * 2.7)), squeeze=False)
    colors = plt.get_cmap("tab20")
    for axis, result in zip(axes.flat, results):
        trace = result.get("trace", [])
        process_ids = [str(segment.get("process_id")) for segment in trace]
        unique_ids = list(dict.fromkeys(process_ids))
        color_map = {process_id: colors(index % 20) for index, process_id in enumerate(unique_ids)}
        for segment in trace:
            start = segment["start_time"]
            duration = segment["duration"]
            process_id = str(segment["process_id"])
            axis.barh(
                [process_id],
                [duration],
                left=[start],
                color=color_map[process_id],
                edgecolor="black",
            )
        axis.set_title(f"{result.get('algorithm')} Gantt chart")
        axis.set_xlabel("Time (time units)")
        axis.set_ylabel("Process")
        axis.grid(axis="x", alpha=0.3)
        axis.legend(
            handles=[Patch(color=color_map[item], label=item) for item in unique_ids],
            loc="upper right",
            title="Execution",
            ncol=min(4, max(1, len(unique_ids))),
        )
    figure.suptitle(f"CPU Scheduling Gantt Charts: {record.get('dataset')}")
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"cpu_gantt_{suffix}.png"))

    for result in results:
        figure, axis = plt.subplots(figsize=(10, 3.5))
        trace = result.get("trace", [])
        process_ids = [str(segment.get("process_id")) for segment in trace]
        unique_ids = list(dict.fromkeys(process_ids))
        for segment in trace:
            process_id = str(segment["process_id"])
            axis.barh(
                [process_id],
                [segment["duration"]],
                left=[segment["start_time"]],
                color=color_map[process_id],
                edgecolor="black",
            )
        axis.set_title(f"{result.get('algorithm')} Gantt Chart: {record.get('dataset')}")
        axis.set_xlabel("Time (time units)")
        axis.set_ylabel("Process")
        axis.grid(axis="x", alpha=0.3)
        axis.legend(
            handles=[Patch(color=color_map[item], label=item) for item in unique_ids],
            loc="upper right",
            title="Execution",
            ncol=min(4, max(1, len(unique_ids))),
        )
        figure.tight_layout()
        charts.append(
            _save_figure(
                figure,
                output_dir,
                f"cpu_gantt_{_slug(result.get('algorithm'))}_{suffix}.png",
            )
        )

    metrics = (
        ("average_waiting_time", "Average waiting time", "Time (time units)"),
        ("average_turnaround_time", "Average turnaround time", "Time (time units)"),
        ("average_response_time", "Average response time", "Time (time units)"),
    )
    labels = [str(result.get("algorithm")) for result in results]
    for key, title, ylabel in metrics:
        values = [float(result["averages"][key]) for result in results]
        figure, axis = plt.subplots(figsize=(8, 5))
        axis.bar(labels, values, color="#3973ac")
        axis.set_title(f"{title}: {record.get('dataset')}")
        axis.set_xlabel("Scheduling algorithm")
        axis.set_ylabel(ylabel)
        axis.tick_params(axis="x", rotation=20)
        axis.grid(axis="y", alpha=0.3)
        for index, value in enumerate(values):
            axis.text(index, value, f"{value:.2f}", ha="center", va="bottom")
        figure.tight_layout()
        charts.append(_save_figure(figure, output_dir, f"cpu_{_slug(key)}_{suffix}.png"))
    return charts


def _generate_memory_charts(record: dict[str, object], output_dir: Path, suffix: str) -> list[Path]:
    results = _algorithm_results(record)
    if not results:
        return []
    labels = [str(result.get("algorithm")) for result in results]
    faults = [result.get("total_page_faults", 0) for result in results]
    hit_rates = [float(result.get("page_hit_rate", 0)) * 100 for result in results]
    charts = []
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(labels, faults, color=["#d95f02", "#1b9e77"][: len(labels)])
    axis.set_title(f"FIFO vs LRU Page Faults: {record.get('dataset')}")
    axis.set_xlabel("Page replacement algorithm")
    axis.set_ylabel("Total page faults (count)")
    axis.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"memory_page_faults_{suffix}.png"))

    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(labels, hit_rates, color=["#7570b3", "#e7298a"][: len(labels)])
    axis.set_title(f"Page Hit Rate Comparison: {record.get('dataset')}")
    axis.set_xlabel("Page replacement algorithm")
    axis.set_ylabel("Page hit rate (%)")
    axis.set_ylim(0, 100)
    axis.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"memory_page_hit_rates_{suffix}.png"))
    return charts


def _generate_disk_charts(record: dict[str, object], output_dir: Path, suffix: str) -> list[Path]:
    results = _algorithm_results(record)
    if not results:
        return []
    labels = [str(result.get("algorithm")) for result in results]
    totals = [result.get("total_head_movement", 0) for result in results]
    charts = []
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(labels, totals, color=["#66c2a5", "#fc8d62"][: len(labels)])
    axis.set_title(f"Total Disk Head Movement: {record.get('dataset')}")
    axis.set_xlabel("Disk scheduling algorithm")
    axis.set_ylabel("Head movement (cylinders)")
    axis.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"disk_total_head_movement_{suffix}.png"))

    figure, axis = plt.subplots(figsize=(9, 5))
    for result in results:
        trace = result.get("trace", [])
        positions = [result.get("initial_head")] + [step.get("head_after") for step in trace]
        steps = list(range(len(positions)))
        axis.plot(steps, positions, marker="o", label=str(result.get("algorithm")))
    axis.set_title(f"Disk Head Movement Trace: {record.get('dataset')}")
    axis.set_xlabel("Service step (0 = initial head)")
    axis.set_ylabel("Head position (cylinder)")
    axis.legend(title="Algorithm")
    axis.grid(alpha=0.3)
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"disk_head_movement_trace_{suffix}.png"))
    return charts


def _generate_deadlock_charts(record: dict[str, object], output_dir: Path, suffix: str) -> list[Path]:
    results = _algorithm_results(record)
    if not results:
        return []
    labels = [str(record.get("dataset"))]
    safe_values = [1 if result.get("system_state") == "SAFE" else 0 for result in results]
    charts = []
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(labels, safe_values, color=["#2ca25f" if value else "#de2d26" for value in safe_values])
    axis.set_title(f"Deadlock Safety State: {record.get('dataset')}")
    axis.set_xlabel("Scenario")
    axis.set_ylabel("Safety state (1 = safe, 0 = unsafe)")
    axis.set_ylim(0, 1.2)
    axis.set_yticks([0, 1], ["Unsafe", "Safe"])
    axis.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    charts.append(_save_figure(figure, output_dir, f"deadlock_safety_summary_{suffix}.png"))
    return charts


def generate_charts(
    results: dict[str, object] | list[dict[str, object]], output_dir: Path
) -> list[Path]:
    """Generate all requested domain charts from actual simulation records."""
    output_dir.mkdir(parents=True, exist_ok=True)
    charts: list[Path] = []
    generators = {
        "cpu_scheduling": _generate_cpu_charts,
        "memory_management": _generate_memory_charts,
        "disk_scheduling": _generate_disk_charts,
        "deadlock_management": _generate_deadlock_charts,
    }
    for index, record in enumerate(_records(results), start=1):
        category = str(record.get("category", "unknown"))
        generator = generators.get(category)
        if generator:
            suffix = f"{index:02d}_{_slug(record.get('dataset', 'dataset'))}"
            charts.extend(generator(record, output_dir, suffix))
    deadlock_records = [
        record for record in _records(results) if record.get("category") == "deadlock_management"
    ]
    if deadlock_records:
        labels: list[str] = []
        values: list[int] = []
        colors: list[str] = []
        for record in deadlock_records:
            for result in record.get("results", []):
                labels.append(str(record.get("dataset", "scenario")))
                is_safe = result.get("system_state") == "SAFE"
                values.append(1 if is_safe else 0)
                colors.append("#2ca25f" if is_safe else "#de2d26")
        if labels:
            figure, axis = plt.subplots(figsize=(max(8, len(labels) * 1.6), 5))
            axis.bar(labels, values, color=colors)
            axis.set_title("Deadlock Safe and Unsafe Scenario Summary")
            axis.set_xlabel("Scenario")
            axis.set_ylabel("Safety state (1 = safe, 0 = unsafe)")
            axis.set_ylim(0, 1.2)
            axis.set_yticks([0, 1], ["Unsafe", "Safe"])
            axis.grid(axis="y", alpha=0.3)
            axis.tick_params(axis="x", rotation=20)
            figure.tight_layout()
            charts.append(_save_figure(figure, output_dir, "deadlock_safe_unsafe_summary.png"))
    if not charts:
        raise ValueError("the supplied results contain no chartable simulation records")
    LOGGER.info("Generated %d analytical charts", len(charts))
    return charts


def generate_chart(
    results: dict[str, object] | list[dict[str, object]], output_dir: Path
) -> Path:
    """Compatibility wrapper that generates all charts and returns the first path."""
    return generate_charts(results, output_dir)[0]


def _number(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def _observations(records: list[dict[str, object]]) -> list[str]:
    observations: list[str] = []
    cpu_records = [record for record in records if record.get("category") == "cpu_scheduling"]
    for record in cpu_records:
        results = record.get("results", [])
        if not results:
            continue
        waiting = [(result.get("algorithm"), result["averages"]["average_waiting_time"]) for result in results]
        turnaround = [(result.get("algorithm"), result["averages"]["average_turnaround_time"]) for result in results]
        response = [(result.get("algorithm"), result["averages"]["average_response_time"]) for result in results]
        best_wait = min(waiting, key=lambda item: item[1])
        best_turnaround = min(turnaround, key=lambda item: item[1])
        best_response = min(response, key=lambda item: item[1])
        observations.append(
            f"For CPU dataset **{record.get('dataset')}**, {best_wait[0]} had the lowest "
            f"average waiting time ({_number(best_wait[1])} time units), {best_turnaround[0]} "
            f"had the lowest average turnaround time ({_number(best_turnaround[1])} time units), "
            f"and {best_response[0]} had the lowest average response time ({_number(best_response[1])} time units)."
        )
    memory_records = [record for record in records if record.get("category") == "memory_management"]
    for record in memory_records:
        results = record.get("results", [])
        if len(results) < 2:
            continue
        faults = [(result.get("algorithm"), result.get("total_page_faults")) for result in results]
        hits = [(result.get("algorithm"), result.get("page_hit_rate")) for result in results]
        best_fault = min(faults, key=lambda item: item[1])
        best_hit = max(hits, key=lambda item: item[1])
        observations.append(
            f"For memory dataset **{record.get('dataset')}**, {best_fault[0]} produced the fewest "
            f"page faults ({best_fault[1]}) and {best_hit[0]} produced the highest page hit rate "
            f"({_number(float(best_hit[1]) * 100)}%)."
        )
    disk_records = [record for record in records if record.get("category") == "disk_scheduling"]
    for record in disk_records:
        results = record.get("results", [])
        if len(results) < 2:
            continue
        movements = [(result.get("algorithm"), result.get("total_head_movement")) for result in results]
        best_movement = min(movements, key=lambda item: item[1])
        observations.append(
            f"For disk dataset **{record.get('dataset')}**, {best_movement[0]} generated the lower "
            f"total head movement ({best_movement[1]} cylinders). The result depends on request "
            "order, head position, cylinder range, and clustering of nearby requests."
        )
    deadlock_records = [record for record in records if record.get("category") == "deadlock_management"]
    safe_count = sum(
        1
        for record in deadlock_records
        for result in record.get("results", [])
        if result.get("system_state") == "SAFE"
    )
    unsafe_count = sum(
        1
        for record in deadlock_records
        for result in record.get("results", [])
        if result.get("system_state") == "UNSAFE"
    )
    if deadlock_records:
        observations.append(
            f"The supplied deadlock scenarios produced {safe_count} safe result(s) and "
            f"{unsafe_count} unsafe result(s). An unsafe Banker's safety result indicates that "
            "no complete safe sequence was found; it does not by itself confirm a current deadlock."
        )
    return observations


def _write_markdown_report(records: list[dict[str, object]], output_dir: Path, tables: list[Path]) -> Path:
    lines = [
        "# OS Resource Management Simulator Analysis",
        "",
        f"Generated: `{datetime.now().isoformat(timespec='seconds')}`",
        "",
        f"Simulation records analyzed: **{len(records)}**",
        "",
        "## Technical observations",
        "",
    ]
    observations = _observations(records)
    if observations:
        lines.extend(f"- {observation}" for observation in observations)
    else:
        lines.append("- No domain results were available for observation.")
    lines.extend(
        [
            "",
            "## Algorithm trade-offs",
            "",
            "- FCFS is simple and preserves arrival order, but a long early job can delay every later job.",
            "- Non-preemptive SJF can reduce waiting for short jobs, while longer jobs may wait behind shorter work.",
            "- Round Robin improves responsiveness through time slicing; its results depend on the quantum and queue arrivals.",
            "- FIFO page replacement is easy to implement, whereas LRU uses recent history and can reduce faults on locality-heavy references.",
            "- SSTF often reduces disk movement when requests cluster near the current head, but its benefit depends on request geometry and it can postpone distant requests.",
            "- Banker's Algorithm evaluates whether a safe completion order exists; safe and unsafe outcomes depend on the available vector, current allocation, and declared maximum claims.",
            "",
            "These observations describe the supplied datasets. They do not establish that any one algorithm is always superior, because workload order, arrival timing, locality, quantum size, and resource distribution change the measured results.",
            "",
            "## Exported comparison tables",
            "",
        ]
    )
    if tables:
        lines.extend(f"- [{path.name}]({path.name})" for path in tables)
    else:
        lines.append("- No comparison tables were generated.")
    report_path = output_dir / "analysis.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def generate_report(
    results: dict[str, object] | list[dict[str, object]],
    output_dir: Path,
    charts_dir: Path | None = None,
) -> Path:
    """Generate JSON summary, CSV tables, and ``analysis.md``.

    When ``charts_dir`` is supplied, all domain charts are generated as part
    of the same report operation.
    """
    records = _records(results)
    output_dir.mkdir(parents=True, exist_ok=True)
    report_json_path = output_dir / f"analysis_report_{_timestamp()}.json"
    report_json_path.write_text(json.dumps(build_report(records), indent=2), encoding="utf-8")
    tables = _write_comparison_tables(records, output_dir)
    if charts_dir is not None:
        generate_charts(records, charts_dir)
    report_path = _write_markdown_report(records, output_dir, tables)
    LOGGER.info("Report generation completed: %s", report_path)
    return report_path

