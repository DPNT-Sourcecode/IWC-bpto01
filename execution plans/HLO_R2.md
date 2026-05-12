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

## Landmines avoided (plan)

What we deliberately guarded against for **HLO_R2**:

| Risk | How we avoided it |
|------|-------------------|
| **R1 hangover** (assuming another “ignore the parameter” trick) | Followed R2’s explicit line **“Use the provided parameter”** and the **John** example; personalized `hello` replaces R1’s literal `Hello, World!`. |
| **Misreading “than”** | Treated the **example string** as authoritative, not the typo *than* / *then*. |
| **Vague “message”** | Pinned output to the **only concrete format** in the brief: comma after `Hello`, space, name, `!`. |
| **Non-string inputs** | Kept a **`str`** check and **`TypeError`** so bad types fail clearly instead of stringifying wrong values. |
| **Round drift** | Documented R1 vs R2 in [HLO_R1.md](./HLO_R1.md) and this file so behavior tracks the **current** `challenges/HLO_R*.txt`. |

**Still deploy-dependent:** trimming, unusual Unicode, or punctuation different from the example would only show up in **Expected vs Actual**; we have not added extra normalization beyond matching the example.

## Checklist

- [x] Implement personalized `hello` in `hello_solution.py`
- [x] Tests updated for R2
- [ ] `deploy` when ready

