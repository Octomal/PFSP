import unittest

from pfsp import (
    PFSPProblem,
    compute_completion_times,
    compute_makespan,
    evaluate_permutation,
    johnson_rule,
    neh_heuristic,
    solve_pfsp,
)


class PFSPTests(unittest.TestCase):
    def test_completion_times_for_simple_permutation(self) -> None:
        processing_times = [[3, 2], [1, 5], [4, 1]]
        completion_times = compute_completion_times(processing_times, [0, 2, 1])

        self.assertEqual(completion_times[0][0], 3)
        self.assertEqual(completion_times[0][1], 5)
        self.assertEqual(completion_times[1][0], 7)
        self.assertEqual(completion_times[1][1], 8)
        self.assertEqual(completion_times[2][0], 8)
        self.assertEqual(completion_times[2][1], 13)

    def test_makespan_matches_expected_value(self) -> None:
        processing_times = [[3, 2], [1, 5], [4, 1]]
        self.assertEqual(compute_makespan(processing_times, [0, 2, 1]), 13)
        self.assertEqual(evaluate_permutation(processing_times, [0, 2, 1]), 13)

    def test_problem_wrapper_exposes_expected_methods(self) -> None:
        problem = PFSPProblem([[2, 3], [3, 1], [4, 2]])
        self.assertEqual(problem.jobs, 3)
        self.assertEqual(problem.machines, 2)
        self.assertEqual(problem.makespan([2, 0, 1]), 10)

    def test_johnson_rule_returns_two_machine_sequence(self) -> None:
        processing_times = [[2, 3], [3, 1], [4, 2]]
        sequence = johnson_rule(processing_times)
        self.assertEqual(len(sequence), 3)
        self.assertEqual(sorted(sequence), [0, 1, 2])

    def test_neh_heuristic_returns_valid_permutation(self) -> None:
        processing_times = [[3, 2], [1, 5], [4, 1]]
        sequence = neh_heuristic(processing_times)
        self.assertEqual(len(sequence), 3)
        self.assertEqual(sorted(sequence), [0, 1, 2])

    def test_solve_pfsp_uses_default_strategy(self) -> None:
        processing_times = [[3, 2], [1, 5], [4, 1]]
        sequence = solve_pfsp(processing_times)
        self.assertEqual(len(sequence), 3)
        self.assertEqual(sorted(sequence), [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
