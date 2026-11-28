"""Independent unit tests for disk scheduling algorithms."""

import tempfile
import unittest
from pathlib import Path

from modules.storage import disk_fcfs, disk_sstf, load_disk_datasets


class StorageTests(unittest.TestCase):
    def test_fcfs_head_movement_is_independently_calculated(self) -> None:
        result = disk_fcfs([98, 183, 37, 122, 14, 65, 67], 53, 199)
        self.assertEqual(result["head_movements"], [45, 85, 146, 85, 108, 51, 2])
        self.assertEqual(result["total_head_movement"], 522)
        self.assertAlmostEqual(result["average_head_movement_per_request"], 522 / 7)

    def test_sstf_head_movement_and_order(self) -> None:
        result = disk_sstf([98, 183, 37, 122, 14, 65, 67], 53, 199)
        self.assertEqual(result["servicing_order"], [65, 67, 37, 14, 98, 122, 183])
        self.assertEqual(result["total_head_movement"], 236)

    def test_duplicate_requests_and_initial_head_are_serviced(self) -> None:
        result = disk_sstf([50, 50, 20, 180, 20, 49], 50, 199)
        self.assertEqual(result["servicing_order"], [50, 50, 49, 20, 20, 180])
        self.assertEqual(result["trace"][0]["movement"], 0)
        self.assertEqual(len(result["trace"]), 6)

    def test_sstf_equal_distance_uses_original_request_order(self) -> None:
        result = disk_sstf([40, 60], 50, 100)
        self.assertEqual(result["servicing_order"], [40, 60])

    def test_single_disk_request(self) -> None:
        result = disk_fcfs([25], 10, 50)
        self.assertEqual(result["total_head_movement"], 15)
        self.assertEqual(result["average_head_movement_per_request"], 15)

    def test_empty_request_queue_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            disk_fcfs([], 0, 100)

    def test_out_of_range_cylinder_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            disk_sstf([101], 50, 100)

    def test_negative_cylinder_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            disk_fcfs([-1], 50, 100)

    def test_missing_and_malformed_disk_datasets(self) -> None:
        datasets = load_disk_datasets(Path("datasets/disk.json"))
        self.assertEqual(len(datasets), 2)
        with self.assertRaisesRegex(ValueError, "not found"):
            load_disk_datasets(Path("datasets/no-disk.json"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("not json", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                load_disk_datasets(path)


if __name__ == "__main__":
    unittest.main()

