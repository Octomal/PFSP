# PFSP

A small Python package for the permutation flow-shop scheduling problem (PFSP).

## Features

- Calculate the makespan for a given job permutation.
- Compute per-job/per-machine completion times.
- Solve small instances exactly with brute force.
- Solve larger instances with a simple NEH-style heuristic.

## Example

```python
from pfsp import calculate_makespan, solve_pfsp

processing_times = [
    [3, 2, 5],
    [4, 1, 3],
]

print(calculate_makespan(processing_times, [0, 2, 1]))
print(solve_pfsp(processing_times))
```
