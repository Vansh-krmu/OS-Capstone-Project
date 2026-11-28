"""Independent unit tests for CPU scheduling algorithms."""

import json
import tempfile
import unittest
from pathlib import Path

from modules.scheduling import (
    Process,
    fcfs,
    load_processes_from_json,
    round_robin,
    sjf_non_preemptive,
)


class SchedulingTests(unittest.TestCase):
    def test_fcfs_metrics_are_independently_calculated(self) -> None:
        processes = [Process("P1", 0, 5), Process("P2", 1, 3), Process("P3", 2, 1)]
        result = fcfs(processes)
        self.assertEqual([row["completion_time"] for row in result["metrics"]], [5, 8, 9])
        self.assertEqual([row["waiting_time"] for row in result["metrics"]], [0, 4, 6])
        self.assertEqual([row["turnaround_time"] for row in result["metrics"]], [5, 7, 7])
        self.assertEqual([row["response_time"] for row in result["metrics"]], [0, 4, 6])
        self.assertAlmostEqual(result["averages"]["average_waiting_time"], 10 / 3)

    def test_sjf_selects_shortest_ready_job(self) -> None:
        processes = [
            Process("P1", 0, 8),
            Process("P2", 1, 4),
            Process("P3", 2, 2),
            Process("P4", 3, 1),
        ]
        result = sjf_non_preemptive(processes)
        self.assertEqual(
            [segment["process_id"] for segment in result["trace"]], ["P1", "P4", "P3", "P2"]
        )
        self.assertEqual([row["completion_time"] for row in result["metrics"]], [8, 15, 11, 9])

    def test_round_robin_metrics_with_quantum_two(self) -> None:
        processes = [Process("P1", 0, 5), Process("P2", 0, 3), Process("P3", 0, 1)]
        result = round_robin(processes, 2)
        self.assertEqual(
            [(segment["process_id"], segment["start_time"], segment["end_time"]) for segment in result["trace"]],
            [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5), ("P1", 5, 7), ("P2", 7, 8), ("P1", 8, 9)],
        )
        self.assertEqual([row["completion_time"] for row in result["metrics"]], [9, 8, 5])
        self.assertEqual([row["response_time"] for row in result["metrics"]], [0, 2, 4])

    def test_single_process_has_zero_wait_and_response(self) -> None:
        process = [Process("P1", 0, 7)]
        for algorithm_result in (fcfs(process), sjf_non_preemptive(process), round_robin(process, 3)):
            row = algorithm_result["metrics"][0]
            self.assertEqual(row["completion_time"], 7)
            self.assertEqual(row["waiting_time"], 0)
            self.assertEqual(row["turnaround_time"], 7)
            self.assertEqual(row["response_time"], 0)

    def test_simultaneous_arrivals_use_original_order_on_sjf_tie(self) -> None:
        processes = [Process("A", 0, 2), Process("B", 0, 2), Process("C", 0, 1)]
        result = sjf_non_preemptive(processes)
        self.assertEqual([segment["process_id"] for segment in result["trace"]], ["C", "A", "B"])

    def test_cpu_idle_period_is_present_in_trace(self) -> None:
        processes = [Process("P1", 3, 2), Process("P2", 7, 1)]
        result = fcfs(processes)
        self.assertEqual(
            [(segment["process_id"], segment["start_time"], segment["end_time"]) for segment in result["trace"]],
            [("IDLE", 0, 3), ("P1", 3, 5), ("IDLE", 5, 7), ("P2", 7, 8)],
        )

    def test_round_robin_handles_arrival_at_slice_boundary(self) -> None:
        processes = [Process("P1", 3, 4), Process("P2", 5, 2)]
        result = round_robin(processes, 2)
        self.assertEqual(
            [(segment["process_id"], segment["start_time"], segment["end_time"]) for segment in result["trace"]],
            [("IDLE", 0, 3), ("P1", 3, 5), ("P2", 5, 7), ("P1", 7, 9)],
        )

    def test_negative_burst_time_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "burst_time"):
            Process("P1", 0, -1)

    def test_empty_process_list_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            fcfs([])

    def test_zero_round_robin_quantum_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "quantum"):
            round_robin([Process("P1", 0, 1)], 0)

    def test_duplicate_process_ids_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate"):
            fcfs([Process("P1", 0, 1), Process("P1", 1, 1)])

    def test_missing_process_dataset_is_reported(self) -> None:
        with self.assertRaisesRegex(ValueError, "not found"):
            load_processes_from_json(Path("datasets/does-not-exist.json"))

    def test_malformed_process_dataset_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{bad json", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                load_processes_from_json(path)

    def test_process_dataset_loads_expected_records(self) -> None:
        processes = load_processes_from_json(Path("datasets/processes.json"))
        self.assertEqual(len(processes), 5)
        self.assertEqual(processes[2], Process("P3", 4, 1))


if __name__ == "__main__":
    unittest.main()

