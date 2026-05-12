# HLO Round 2 — Hello friend

Design notes for [challenges/HLO_R2.txt](../challenges/HLO_R2.txt). Executable tests: `test/solution_tests/HLO/`.

Work **functional**, **unambiguous**, and **Pythonic**; details in [README.md](./README.md#working-standards).

## Where things live

| Piece | Location |
|--------|-----------|
| Challenge text | `challenges/HLO_R2.txt` |
| Implementation | `lib/solutions/HLO/hello_solution.py` — same `HelloSolution.hello` as R1; **behavior changes** for R2 |
| Wiring | `lib/entry_point_mapping.py` — `hello` → `HelloSolution.hello` |

## Spec (R2)

- **`hello(string) -> string`**
- Use the **provided name** in the message.
- Example: **`"John"`** → **`"Hello, John!"`**

## Spec literacy note

R1 required the **literal** `Hello, World!` (word “world” in the story). R2 explicitly reverses that: **personalize** with the parameter. Same method name; **read the current round file** after each transition.

## Chosen format (R2)

**`Hello, {friend_name}!`** — exact punctuation and spacing as in the challenge example.

## Checklist

- [x] Implement personalized `hello` in `hello_solution.py`
- [x] Tests updated for R2
- [ ] `deploy` when ready
