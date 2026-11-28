"""Integration tests for datasets, menu handling, reporting, and CLI paths."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from modules import deadlock, memory, reporting, scheduling, storage


class IntegrationTests(unittest.TestCase):
    def test_all_sample_datasets_load(self) -> None:
        self.assertEqual(len(scheduling.load_processes_from_json(Path("datasets/processes.json"))), 5)
        self.assertEqual(len(memory.load_memory_datasets(Path("datasets/memory.json"))), 3)
        self.assertEqual(len(deadlock.load_deadlock_datasets(Path("datasets/deadlock.json"))), 2)
        self.assertEqual(len(storage.load_disk_datasets(Path("datasets/disk.json"))), 2)

    def test_invalid_menu_choice_raises_clear_error(self) -> None:
        with patch("builtins.input", return_value="bad"):
            with self.assertRaisesRegex(ValueError, "invalid choice"):
                main._read_menu_choice("", {"0", "1"})

    def test_report_generation_writes_markdown_csv_and_png(self) -> None:
        process = scheduling.Process("P1", 0, 2)
        records = [
            {
                "record_type": "simulation",
                "category": "cpu_scheduling",
                "dataset": "integration",
                "created_at": "test",
                "results": [scheduling.fcfs([process]), scheduling.sjf_non_preemptive([process]), scheduling.round_robin([process], 1)],
            },
            {
                "record_type": "simulation",
                "category": "memory_management",
                "dataset": "integration",
                "created_at": "test",
                "results": memory.compare_algorithms([1, 2, 1], 2),
            },
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            results_dir = root / "results"
            charts_dir = root / "charts"
            report_path = reporting.generate_report(records, results_dir, charts_dir)
            self.assertTrue(report_path.is_file())
            self.assertIn("SJF", report_path.read_text(encoding="utf-8"))
            self.assertTrue((results_dir / "analysis.md").is_file())
            self.assertTrue((results_dir / "cpu_scheduling_comparison.csv").is_file())
            self.assertTrue((results_dir / "memory_management_comparison.csv").is_file())
            self.assertTrue(list(charts_dir.glob("cpu_gantt_*.png")))
            self.assertTrue(list(charts_dir.glob("memory_page_faults_*.png")))

    def test_saved_record_round_trip_is_json_serializable(self) -> None:
        result = storage.disk_fcfs([10, 20], 0, 50)
        record = {"category": "disk_scheduling", "dataset": "round-trip", "results": [result]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            loaded = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["results"][0]["total_head_movement"], 20)

    def test_main_help_command_succeeds(self) -> None:
        completed = subprocess.run(
            [sys.executable, "main.py", "--help"],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0)
        self.assertIn("--demo", completed.stdout)

    def test_main_invalid_choice_recovers_to_exit(self) -> None:
        with patch("builtins.input", side_effect=["bad", "0"]), patch("builtins.print") as printer:
            main.main()
        printed = " ".join(str(call) for call in printer.call_args_list)
        self.assertIn("invalid choice", printed)

    def test_cli_invalid_choice_recovers_without_traceback(self) -> None:
        completed = subprocess.run(
            [sys.executable, "main.py"],
            input="9\n0\n",
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0)
        self.assertIn("invalid choice", completed.stdout)
        self.assertIn("Goodbye.", completed.stdout)
        self.assertNotIn("Traceback", completed.stdout + completed.stderr)


if __name__ == "__main__":
    unittest.main()

