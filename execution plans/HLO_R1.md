# HLO Round 1 — Hello world

> **Later round:** [HLO_R2.md](./HLO_R2.md) — personalized greeting; overrides R1 behavior in code once you reach that round.

Design notes for [challenges/HLO_R1.txt](../challenges/HLO_R1.txt) (written by the server when the round starts). Executable tests live under `test/solution_tests/`.

Work **functional**, **unambiguous**, and **Pythonic**; details in [README.md](./README.md#working-standards) in this folder.

## Where things live

| Piece | Location |
|--------|-----------|
| Challenge text (authoritative) | `challenges/HLO_R1.txt` |
| Your implementation | `lib/solutions/HLO/hello_solution.py` — class `HelloSolution`, method **`hello(self, friend_name)`** |
| Server wiring | `lib/entry_point_mapping.py` — `hello` → `HelloSolution.hello(*args)` |
| Local tests | `test/solution_tests/HLO/test_hello_solution.py` |

## Chosen message format (server-confirmed)

**Always return the exact literal `Hello, World!`** — the copy says “hello to the **world**”, not to the supplied name; server tests ignore `friend_name` for the expected string. The parameter is still validated as `str` for a clear contract and local tests.

## Spec (from challenge file)

- **`hello(string) -> string`**
- **Input:** a string (a **name**).
- **Output:** a string (a **message**).
- Wording is intentionally vague (“say hello to the world”); wrong first guesses can draw **penalties** and **feedback**—use deploy feedback to adjust the exact message format if needed.

## Plan of attack

1. **Read** `challenges/HLO_R1.txt` once per round refresh (server may update it on later rounds).
2. **Implement** `HelloSolution.hello`:
   - Keep the **`hello(self, friend_name)`** signature.
   - **Input guard (recommended, same spirit as SUM):** if `friend_name` is not a `str`, raise **`TypeError`** with a short message (no silent coercion from arbitrary types).
   - **Message format (iteration 1):** pick one clear convention and document it here after the first deploy, e.g. a single-line greeting that includes the name. If server feedback says otherwise, change only the formatting logic and re-deploy.
3. **Add tests** in `test/solution_tests/HLO/test_hello_solution.py`:
   - Parametrized cases for a few sample names (once the chosen format is fixed).
   - `pytest.raises(TypeError)` for non-`str` inputs (`None`, `123` as int, etc.).
4. **Run locally:** from project top level,  
   `$env:PYTHONPATH = "lib"; python -m pytest -q test/solution_tests/HLO/`
5. **Deploy** from the challenge console when ready; read any feedback before the next code change.

## Checklist

- [x] Implement `hello` in `hello_solution.py`
- [x] Add `test/solution_tests/HLO/test_hello_solution.py`
- [x] Pytest green for `HLO/`
- [ ] `deploy` in server console; adjust format if feedback requires it

