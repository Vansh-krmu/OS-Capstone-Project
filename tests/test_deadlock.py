"""Independent unit tests for Banker's Algorithm."""

import tempfile
import unittest
from pathlib import Path

from modules.deadlock import bankers_algorithm, load_deadlock_datasets


class DeadlockTests(unittest.TestCase):
    def test_safe_resource_allocation_has_expected_sequence(self) -> None:
        allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
        maximum = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
        result = bankers_algorithm(allocation, maximum, [3, 3, 2])
        self.assertTrue(result["is_safe"])
        self.assertEqual(result["safe_sequence"], ["P1", "P3", "P4", "P0", "P2"])

    def test_need_matrix_is_maximum_minus_allocation(self) -> None:
        result = bankers_algorithm([[1, 0], [0, 1]], [[2, 2], [1, 3]], [1, 1])
        self.assertEqual(result["need"], [[1, 2], [1, 2]])

    def test_unsafe_resource_allocation_has_no_safe_sequence(self) -> None:
        result = bankers_algorithm(
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
            [0, 0, 0],
        )
        self.assertFalse(result["is_safe"])
        self.assertEqual(result["system_state"], "UNSAFE")
        self.assertEqual(result["safe_sequence"], [])
        self.assertFalse(result["deadlock_confirmed"])

    def test_invalid_matrix_row_count_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "process rows"):
            bankers_algorithm([[0, 0]], [[1, 1], [1, 1]], [1, 1])

    def test_invalid_matrix_column_count_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "exactly 2 resources"):
            bankers_algorithm([[0]], [[1]], [1], process_count=1, resource_count=2)

    def test_allocation_exceeding_maximum_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot exceed maximum"):
            bankers_algorithm([[2]], [[1]], [0])

    def test_negative_resource_value_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-negative"):
            bankers_algorithm([[0]], [[1]], [-1])

    def test_zero_resource_count_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "positive integer"):
            bankers_algorithm([[]], [[]], [], process_count=1, resource_count=0)

    def test_deadlock_dataset_contains_safe_and_unsafe_cases(self) -> None:
        datasets = load_deadlock_datasets(Path("datasets/deadlock.json"))
        results = [
            bankers_algorithm(
                dataset["allocation"], dataset["maximum"], dataset["available"],
                dataset["number_of_processes"], dataset["number_of_resources"],
            )
            for dataset in datasets
        ]
        self.assertEqual([result["system_state"] for result in results], ["SAFE", "UNSAFE"])

    def test_missing_and_malformed_deadlock_datasets(self) -> None:
        with self.assertRaisesRegex(ValueError, "not found"):
            load_deadlock_datasets(Path("datasets/no-deadlock.json"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                load_deadlock_datasets(path)


if __name__ == "__main__":
    unittest.main()

