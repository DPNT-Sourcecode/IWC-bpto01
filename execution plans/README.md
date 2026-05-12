Human-readable execution plans for challenges live in `execution plans/`. Automated tests live under `test/solution_tests/`.

## Working standards

- **Functional:** Prefer the smallest change that satisfies the spec; code must behave correctly for the stated inputs and outputs. Avoid speculative features and over-engineering.
- **Unambiguous:** Names, control flow, and error messages should make intent obvious. Document any assumption the server does not spell out (e.g. greeting format) once you lock it in after feedback.
- **Pythonic:** Follow normal Python style (PEP 8, sensible `snake_case`, clear public APIs). Use concise docstrings where they help a reader; keep modules and functions focused.

## Spec literacy (warmup lesson)

Natural-language briefs can **sound** like one rule while the **tests** encode another.

- **Read literal phrases carefully** — e.g. “hello to the **world**” meant the exact string `Hello, World!`, not “hello to the **name** you were given.”
- **Parameters can be red herrings** — an argument may exist for API shape or future rounds while round 1 expects a **fixed** or **special-case** answer.
- **Use failed deploys as signal** — Expected vs Actual in the console is the ground truth; update the plan doc and tests to match before guessing again.

## Pre-deploy review (landmines and over-engineering)

Use this checklist on every round before **`deploy`** (copy a subset into the round’s execution plan if useful).

**Landmines**

- Round constraints still respected (e.g. “do not change logic yet”, penalties)?
- Natural-language vs automated expectations (literal phrases, unused parameters)?
- One source of truth for shared constants (timestamps, format strings)?
- Test harness vs production path (types, `dict` vs dataclass) — same behaviour, different wrappers?
- Stubs or “obvious bugs” — change only when the challenge or feedback says so?

**Over-engineering**

- Smallest change that meets the spec; no speculative “future proofing”?
- No redundant tests or abstractions unless they clarify documented behaviour?
- Prefer extending existing patterns (`run_queue`, parametrized cases) over new frameworks?

