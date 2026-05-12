# SUM Round 1 — Add two numbers

Design notes for [challenges/SUM_R1.txt](../challenges/SUM_R1.txt). Executable tests live under `test/solution_tests/`.

Work **functional**, **unambiguous**, and **Pythonic**; details in [README.md](./README.md#working-standards) in this folder.

## Goal

Implement `sum(a, b) -> int` for integers **a, b** in **0–100** (inclusive per challenge text).

## Acceptance criteria

- Inputs: two integers each between 0 and 100.
- Output: integer equal to **a + b**.
- Server validates only after you type **`deploy`** in the challenge console.

## Implementation

- **File:** `lib/solutions/SUM/sum_solution.py`
- **Class:** `SumSolution` with **`compute(self, x, y)`** — must keep this shape (wired in `entry_point_mapping.py`).
- **Variables:** `x` and `y` are the two addends passed in from the runner.
- **Before adding:** confirm both values are **numeric** (recommended: `int`, or `float` only when it represents a whole number; **reject `bool`** so `True`/`False` are not treated as `1`/`0` unless you explicitly choose otherwise).
- **On failure:** raise **`TypeError`** or **`ValueError`** with a **short, explicit message** (no bare `except`, no fake numeric results). That is the graceful path: clear failure for operators and visible failed requests if bad data appears.
- **On success:** return the sum as an **`int`** (normal server cases stay in the 0–100 spec domain).

## Local tests

- **File:** `test/solution_tests/SUM/test_sum_solution.py`
- Parametrized **valid** cases (edges 0 and 100, symmetry, a few interior pairs).
- **`pytest.raises`** for **non-numeric** operands (e.g. `None`, `str`, list) matching the implementation’s exception type.

From **project top level** (`accelerate_runner/`, next to `execution plans/`, `lib/`, `test/`):

```powershell
$env:PYTHONPATH = "lib"; python -m pytest -q test/solution_tests/SUM/
```

## Server check

1. Run `send_command_to_server.py` (with `PYTHONPATH=lib`).
2. **`start`**, then **`deploy`** when ready.
3. Watch console for failed requests.

