"""Initial smoke tests for the project scaffold."""

import unittest

from modules.scheduling import Process


class ProjectStructureTests(unittest.TestCase):
    def test_process_record_can_be_created(self) -> None:
        process = Process("P1", arrival_time=0, burst_time=5)
        self.assertEqual(process.process_id, "P1")
        self.assertEqual(process.burst_time, 5)


if __name__ == "__main__":
    unittest.main()

