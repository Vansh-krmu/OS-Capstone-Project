"""Independent unit tests for page replacement algorithms."""

import tempfile
import unittest
from pathlib import Path

from modules.memory import (
    fifo_page_replacement,
    load_memory_datasets,
    lru_page_replacement,
)


class MemoryTests(unittest.TestCase):
    def test_fifo_classic_fault_count(self) -> None:
        result = fifo_page_replacement([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2], 3)
        self.assertEqual(result["total_page_faults"], 10)
        self.assertEqual(result["total_page_hits"], 3)

    def test_lru_classic_fault_count(self) -> None:
        result = lru_page_replacement([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2], 3)
        self.assertEqual(result["total_page_faults"], 9)
        self.assertEqual(result["total_page_hits"], 4)

    def test_single_memory_frame(self) -> None:
        for algorithm in (fifo_page_replacement, lru_page_replacement):
            result = algorithm([1, 2, 1, 2], 1)
            self.assertEqual(result["total_page_faults"], 4)
            self.assertEqual(result["total_page_hits"], 0)

    def test_zero_memory_frames_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "positive"):
            fifo_page_replacement([1], 0)

    def test_repeated_page_requests_are_hits_after_first_fault(self) -> None:
        result = lru_page_replacement([4, 4, 4, 4], 2)
        self.assertEqual(result["total_page_faults"], 1)
        self.assertEqual(result["total_page_hits"], 3)
        self.assertEqual([step["status"] for step in result["trace"]], ["FAULT", "HIT", "HIT", "HIT"])

    def test_fault_and_hit_rates_are_calculated(self) -> None:
        result = fifo_page_replacement([1, 2, 1, 3], 2)
        self.assertAlmostEqual(result["page_fault_rate"], 3 / 4)
        self.assertAlmostEqual(result["page_hit_rate"], 1 / 4)

    def test_invalid_negative_page_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-negative"):
            lru_page_replacement([1, -1], 2)

    def test_empty_reference_string_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            fifo_page_replacement([], 2)

    def test_memory_trace_records_replacement(self) -> None:
        result = fifo_page_replacement([1, 2, 3], 2)
        self.assertEqual(result["trace"][2]["replaced_page"], 1)
        self.assertEqual(result["trace"][2]["frames"], [3, 2])

    def test_memory_dataset_loading_and_missing_file(self) -> None:
        datasets = load_memory_datasets(Path("datasets/memory.json"))
        self.assertEqual(len(datasets), 3)
        with self.assertRaisesRegex(ValueError, "not found"):
            load_memory_datasets(Path("datasets/missing-memory.json"))

    def test_malformed_memory_dataset_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("[", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                load_memory_datasets(path)


if __name__ == "__main__":
    unittest.main()

