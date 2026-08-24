from __future__ import annotations

from typing import List, Sequence


ProcessingTimes = Sequence[Sequence[float]]
Permutation = Sequence[int]


class PFSPProblem:
    """A simple permutation flow shop scheduling problem representation."""

    def __init__(self, processing_times: ProcessingTimes) -> None:
        self.processing_times = _validate_processing_times(processing_times)
        self.jobs = len(self.processing_times)
        self.machines = len(self.processing_times[0]) if self.jobs else 0

    def completion_times(
        self,
        permutation: Permutation | None = None,
        *,
        allow_partial: bool = False,
    ) -> List[List[float]]:
        return compute_completion_times(self.processing_times, permutation, allow_partial=allow_partial)

    def makespan(self, permutation: Permutation | None = None, *, allow_partial: bool = False) -> float:
        return compute_makespan(self.processing_times, permutation, allow_partial=allow_partial)

    def solve(self, strategy: str = "neh") -> List[int]:
        return solve_pfsp(self.processing_times, strategy=strategy)


def _validate_processing_times(processing_times: ProcessingTimes) -> List[List[float]]:
    if not processing_times:
        raise ValueError("processing_times must not be empty")

    normalized: List[List[float]] = []
    for index, row in enumerate(processing_times):
        if not isinstance(row, Sequence):
            raise TypeError(f"job {index} processing times must be a sequence")
        if len(row) == 0:
            raise ValueError("each job must have at least one processing time")
        normalized.append([float(value) for value in row])

    machine_count = len(normalized[0])
    for row in normalized[1:]:
        if len(row) != machine_count:
            raise ValueError("all jobs must provide the same number of processing times")

    return normalized


def _normalize_permutation(
    permutation: Permutation | None,
    job_count: int,
    *,
    allow_partial: bool = False,
) -> List[int]:
    if permutation is None:
        return list(range(job_count))

    if len(permutation) > job_count:
        raise ValueError(f"permutation must contain at most {job_count} jobs")
    if not allow_partial and len(permutation) != job_count:
        raise ValueError(f"permutation must contain {job_count} jobs")

    normalized = []
    seen = set()
    for index, job in enumerate(permutation):
        if not isinstance(job, int):
            raise TypeError(f"permutation entry {index} must be an integer")
        if job < 0 or job >= job_count:
            raise ValueError(f"permutation entry {job} is out of range")
        if job in seen:
            raise ValueError(f"permutation contains duplicate job {job}")
        seen.add(job)
        normalized.append(job)

    return normalized


def compute_completion_times(
    processing_times: ProcessingTimes,
    permutation: Permutation | None = None,
    *,
    allow_partial: bool = False,
) -> List[List[float]]:
    """Compute the completion times matrix for a given permutation.

    The returned matrix has one row per job in the supplied permutation and one
    column per machine. The last element is the schedule makespan.
    """

    normalized = _validate_processing_times(processing_times)
    order = _normalize_permutation(permutation, len(normalized), allow_partial=allow_partial)

    completion_times_matrix: List[List[float]] = []
    for job_index, job in enumerate(order):
        row: List[float] = []
        for machine_index in range(len(normalized[0])):
            if job_index == 0 and machine_index == 0:
                value = normalized[job][machine_index]
            elif job_index == 0:
                value = row[-1] + normalized[job][machine_index]
            elif machine_index == 0:
                value = completion_times_matrix[job_index - 1][machine_index] + normalized[job][machine_index]
            else:
                value = max(
                    completion_times_matrix[job_index - 1][machine_index],
                    row[-1],
                ) + normalized[job][machine_index]
            row.append(value)
        completion_times_matrix.append(row)

    return completion_times_matrix


def compute_makespan(
    processing_times: ProcessingTimes,
    permutation: Permutation | None = None,
    *,
    allow_partial: bool = False,
) -> float:
    """Compute the makespan of a given permutation."""

    matrix = compute_completion_times(processing_times, permutation, allow_partial=allow_partial)
    return float(matrix[-1][-1]) if matrix else 0.0


def makespan(
    processing_times: ProcessingTimes,
    permutation: Permutation | None = None,
    *,
    allow_partial: bool = False,
) -> float:
    """Backward-compatible alias for :func:`compute_makespan`."""

    return compute_makespan(processing_times, permutation, allow_partial=allow_partial)


def evaluate_permutation(
    processing_times: ProcessingTimes,
    permutation: Permutation | None = None,
    *,
    allow_partial: bool = False,
) -> float:
    """Evaluate a job ordering by its makespan."""

    return compute_makespan(processing_times, permutation, allow_partial=allow_partial)


def johnson_rule(processing_times: ProcessingTimes) -> List[int]:
    """Construct a permutation for a two-machine flow shop using Johnson's rule."""

    normalized = _validate_processing_times(processing_times)
    if len(normalized[0]) != 2:
        raise ValueError("Johnson's rule requires exactly two machines")

    early_jobs: List[int] = []
    late_jobs: List[int] = []
    for job in range(len(normalized)):
        p1, p2 = normalized[job][0], normalized[job][1]
        if p1 <= p2:
            early_jobs.append(job)
        else:
            late_jobs.append(job)

    early_jobs = sorted(early_jobs, key=lambda job: normalized[job][0])
    late_jobs = sorted(late_jobs, key=lambda job: normalized[job][1], reverse=True)
    return early_jobs + late_jobs


def neh_heuristic(processing_times: ProcessingTimes) -> List[int]:
    """Build a permutation using the NEH heuristic."""

    normalized = _validate_processing_times(processing_times)
    if len(normalized) <= 1:
        return list(range(len(normalized)))

    jobs = sorted(range(len(normalized)), key=lambda job: sum(normalized[job]), reverse=True)
    partial = [jobs[0]]

    for job in jobs[1:]:
        best_order = None
        best_makespan = float("inf")
        for position in range(len(partial) + 1):
            candidate = partial[:position] + [job] + partial[position:]
            candidate_makespan = compute_makespan(normalized, candidate, allow_partial=True)
            if candidate_makespan < best_makespan:
                best_makespan = candidate_makespan
                best_order = candidate
        partial = best_order or partial

    return partial


def solve_pfsp(processing_times: ProcessingTimes, strategy: str = "neh") -> List[int]:
    """Solve a PFSP instance using a simple built-in heuristic."""

    normalized = _validate_processing_times(processing_times)
    strategy_name = (strategy or "neh").lower()
    if strategy_name == "johnson":
        return johnson_rule(normalized)
    if strategy_name in {"neh", "neh_heuristic"}:
        return neh_heuristic(normalized)
    raise ValueError(f"unsupported strategy: {strategy}")


__all__ = [
    "PFSPProblem",
    "compute_completion_times",
    "compute_makespan",
    "evaluate_permutation",
    "johnson_rule",
    "makespan",
    "neh_heuristic",
    "solve_pfsp",
]
