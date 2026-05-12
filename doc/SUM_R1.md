# SUM Round 1 — Add two numbers

Design notes for [challenges/SUM_R1.txt](../challenges/SUM_R1.txt). Executable tests live under `test/solution_tests/`.

## Goal

Implement `sum(a, b) -> int` for integers **a, b** in **0–100** (inclusive per challenge text).

## Acceptance criteria

- Inputs: two integers each between 0 and 100.
- Output: integer equal to **a + b**.
- Server validates only after you type **`deploy`** in the challenge console.

## Implementation

- **File:** `lib/solutions/SUM/sum_solution.py`
- **Class:** `SumSolution` with **`compute(self, x, y)`** — must keep this shape (wired in `entry_point_mapping.py`).
- **Logic:** return `x + y`. No extra validation required by the spec.

## Local tests

- **File:** `test/solution_tests/SUM/test_sum_solution.py`
- Covers edge cases (0, 100) and a few interior pairs via `@pytest.mark.parametrize`.

From **project top level** (`accelerate_runner/`, next to `doc/`, `lib/`, `test/`):

```powershell
$env:PYTHONPATH = "lib"; python -m pytest -q test/solution_tests/SUM/
```

## Server check

1. Run `send_command_to_server.py` (with `PYTHONPATH=lib`).
2. **`start`**, then **`deploy`** when ready.
3. Watch console for failed requests.
