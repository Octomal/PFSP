"""Simple utilities for the permutation flow-shop scheduling problem (PFSP)."""

from __future__ import annotations

from itertools import permutations
from typing import List, Sequence, Tuple, Union

ProcessingTimes = Sequence[Sequence[Union[int, float]]]
Permutation = Sequence[int]


def normalize_processing_times(processing_times: ProcessingTimes) -> Tuple[Tuple[float, ...], ...]:
    """Normalise the input matrix to a tuple of tuples of numbers."""
    if not processing_times:
        raise ValueError("processing_times must not be empty")

    rows: List[Tuple[float, ...]] = []
    for row in processing_times:
        values = tuple(float(value) for value in row)
        rows.append(values)

    if not rows:
        raise ValueError("processing_times must contain at least one machine")

    width = len(rows[0])
    if width == 0:
        raise ValueError("processing_times must contain at least one job")

    for row in rows[1:]:
        if len(row) != width:
            raise ValueError("all rows in processing_times must have the same length")

    return tuple(rows)


def normalize_permutation(permutation: Permutation | None, job_count: int) -> Tuple[int, ...] | None:
    """Validate and normalise a permutation of jobs."""
    if permutation is None:
        return None

    values = []
    for value in permutation:
        if isinstance(value, bool):
            raise ValueError("permutation values must be integers")
        if isinstance(value, int):
            normalized_value = value
        elif isinstance(value, float) and value.is_integer():
            normalized_value = int(value)
        else:
            raise ValueError("permutation values must be integers")
        values.append(normalized_value)

    values_tuple = tuple(values)
    if len(values_tuple) != job_count:
        raise ValueError(f"permutation length must be {job_count}")

    if len(set(values_tuple)) != job_count:
        raise ValueError("permutation must contain each job exactly once")

    if all(0 <= value < job_count for value in values_tuple):
        return values_tuple

    if all(1 <= value <= job_count for value in values_tuple):
        return tuple(value - 1 for value in values_tuple)

    raise ValueError("permutation values must be 0-based indices or 1-based job IDs")


def calculate_makespan(processing_times: ProcessingTimes, permutation: Permutation | None = None) -> float:
    """Calculate the makespan for a given permutation of jobs."""
    matrix = normalize_processing_times(processing_times)
    job_count = len(matrix[0])
    machine_count = len(matrix)
    ordered_jobs = normalize_permutation(permutation, job_count)
    if ordered_jobs is None:
        ordered_jobs = tuple(range(job_count))

    machine_completion = [0.0] * machine_count
    for job in ordered_jobs:
        current_time = 0.0
        for machine in range(machine_count):
            current_time = max(current_time, machine_completion[machine])
            machine_completion[machine] = current_time + matrix[machine][job]
            current_time = machine_completion[machine]

    return machine_completion[-1]


def compute_completion_times(processing_times: ProcessingTimes, permutation: Permutation | None = None) -> List[List[float]]:
    """Return the job-by-machine completion-time matrix for a given permutation."""
    matrix = normalize_processing_times(processing_times)
    job_count = len(matrix[0])
    machine_count = len(matrix)
    ordered_jobs = normalize_permutation(permutation, job_count)
    if ordered_jobs is None:
        ordered_jobs = tuple(range(job_count))

    completion_times = [[0.0 for _ in range(machine_count)] for _ in range(len(ordered_jobs))]
    machine_completion = [0.0] * machine_count
    for position, job in enumerate(ordered_jobs):
        current_time = 0.0
        for machine in range(machine_count):
            current_time = max(current_time, machine_completion[machine])
            machine_completion[machine] = current_time + matrix[machine][job]
            current_time = machine_completion[machine]
            completion_times[position][machine] = machine_completion[machine]

    return completion_times


def solve_pfsp(processing_times: ProcessingTimes, algorithm: str = "auto") -> Tuple[Tuple[int, ...], float]:
    """Return the best known job sequence and its makespan for the instance."""
    matrix = normalize_processing_times(processing_times)
    job_count = len(matrix[0])
    if job_count <= 8 and algorithm.lower() in {"auto", "bruteforce", "exact"}:
        best_sequence = None
        best_makespan = float("inf")
        for candidate in permutations(range(job_count)):
            candidate_makespan = calculate_makespan(matrix, candidate)
            if candidate_makespan < best_makespan:
                best_makespan = candidate_makespan
                best_sequence = candidate
        return best_sequence, best_makespan

    job_priorities = sorted(
        range(job_count),
        key=lambda job: sum(matrix[machine][job] for machine in range(len(matrix))),
        reverse=True,
    )
    sequence: List[int] = []
    for job in job_priorities:
        best_candidate = None
        best_makespan = float("inf")
        for index in range(len(sequence) + 1):
            candidate = tuple(sequence[:index] + [job] + sequence[index:])
            candidate_makespan = calculate_makespan(matrix, candidate)
            if candidate_makespan < best_makespan:
                best_makespan = candidate_makespan
                best_candidate = candidate
        sequence = list(best_candidate)

    return tuple(sequence), best_makespan


def solve(processing_times: ProcessingTimes, permutation: Permutation | None = None, algorithm: str = "auto") -> Tuple[Tuple[int, ...], float]:
    """Convenience wrapper for solving or validating a PFSP sequence."""
    if permutation is not None:
        normalized = normalize_permutation(permutation, len(normalize_processing_times(processing_times)[0]))
        return normalized, calculate_makespan(processing_times, normalized)
    return solve_pfsp(processing_times, algorithm=algorithm)


def evaluate_sequence(processing_times: ProcessingTimes, permutation: Permutation | None = None) -> float:
    """Alias for calculate_makespan."""
    return calculate_makespan(processing_times, permutation)


__all__ = [
    "calculate_makespan",
    "compute_completion_times",
    "evaluate_sequence",
    "normalize_permutation",
    "normalize_processing_times",
    "solve",
    "solve_pfsp",
]
