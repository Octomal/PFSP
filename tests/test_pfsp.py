import unittest

from pfsp import calculate_makespan, solve_pfsp


class TestPFSP(unittest.TestCase):
    def test_calculate_makespan(self) -> None:
        processing_times = [
            [3, 2, 5],
            [4, 1, 3],
        ]
        self.assertEqual(calculate_makespan(processing_times, [0, 2, 1]), 12)

    def test_solve_pfsp(self) -> None:
        processing_times = [
            [2, 3, 1],
            [4, 1, 2],
            [5, 2, 3],
        ]
        sequence, makespan = solve_pfsp(processing_times)
        self.assertEqual(len(sequence), 3)
        self.assertEqual(sorted(sequence), [0, 1, 2])
        self.assertEqual(makespan, calculate_makespan(processing_times, sequence))
        self.assertGreaterEqual(makespan, 0)


if __name__ == "__main__":
    unittest.main()
