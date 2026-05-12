Human-readable execution plans for challenges live in `execution plans/`. Automated tests live under `test/solution_tests/`.

## Working standards

- **Functional:** Prefer the smallest change that satisfies the spec; code must behave correctly for the stated inputs and outputs. Avoid speculative features and over-engineering.
- **Unambiguous:** Names, control flow, and error messages should make intent obvious. Document any assumption the server does not spell out (e.g. greeting format) once you lock it in after feedback.
- **Pythonic:** Follow normal Python style (PEP 8, sensible `snake_case`, clear public APIs). Use concise docstrings where they help a reader; keep modules and functions focused.


