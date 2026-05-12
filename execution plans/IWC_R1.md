# IWC Round 1 — The Legacy Queue

> **Next round:** [IWC_R2.md](./IWC_R2.md) — task deduplication; legacy code may be edited.

Design notes for [challenges/IWC_R1.txt](../challenges/IWC_R1.txt). Tests: `test/solution_tests/IWC/`.

Work **functional**, **unambiguous**, and **Pythonic**; details in [README.md](./README.md#working-standards).

## Relationship to past solutions (HLO, SUM)

**None.** HLO and SUM are unrelated single-method exercises. **IWC** is its own track: a **priority queue** with `enqueue` / `dequeue` / `size` / `age` / `purge`.

**Internal wiring (this repo only):**

| Layer | Role |
|--------|------|
| [`lib/entry_point_mapping.py`](../lib/entry_point_mapping.py) | `enqueue` / `dequeue` / `size` / `age` / `purge` — builds `TaskSubmission`, converts dequeue dataclass to `dict` for the runner |
| [`lib/solutions/IWC/queue_solution_entrypoint.py`](../lib/solutions/IWC/queue_solution_entrypoint.py) | Thin facade over `Queue` |
| [`lib/solutions/IWC/queue_solution_legacy.py`](../lib/solutions/IWC/queue_solution_legacy.py) | **`Queue`** — **legacy** prioritisation (Rule of 3, timestamp ordering, dependency resolution) |
| [`lib/solutions/IWC/task_types.py`](../lib/solutions/IWC/task_types.py) | `TaskSubmission`, `TaskDispatch` |

## R1 instruction (critical)

> **“Do not make changes to the logic yet.”**  
> **“You are encouraged to write tests that help surface how the current prioritisation logic behaves.”**

**Plan for this round:** treat [`queue_solution_legacy.py`](../lib/solutions/IWC/queue_solution_legacy.py) as **read-only**. Add or extend **tests only** (and this execution plan). **`deploy`** when tests document the three documented behaviors and you are confident nothing else is required for R1.

## Spec summary (methods under test)

- **`enqueue(task)`** → `int` — queue size after enqueue (includes dependency inserts per legacy rules).
- **`dequeue()`** → task object or **null** when empty.
- **`size()`** → pending count.
- **`age()`** → internal age in seconds (legacy stub returns **`0`** today — do not “fix” unless a later round says so).
- **`purge()`** → `bool` — clear queue (**`True`** on success in legacy).

## Behaviour to capture in tests (from challenge)

1. **Rule of 3** — After a user has **≥3** tasks in the queue, **all** of that user’s tasks sort ahead of others (see challenge Example #1).
2. **Timestamp ordering** — Same priority → **older** `timestamp` dequeues first (Example #2).
3. **Dependency resolution** — Enqueuing a task pulls in **`depends_on`** providers first (Example #3 — `credit_check` → `companies_house` then `credit_check`).

Use the **exact timestamps** from `IWC_R1.txt` in tests so expectations stay aligned with the brief. Use **one shared constant** for the shared noon string so Example #1 / #2 “older” / #3 cannot drift apart.

## Test harness already in repo

- [`test/solution_tests/IWC/utils.py`](../test/solution_tests/IWC/utils.py) — `call_enqueue`, `call_dequeue`, `call_size`, `call_age`, `run_queue`, `iso_ts`.
- [`test/solution_tests/IWC/test_queue_solution.py`](../test/solution_tests/IWC/test_queue_solution.py) — smoke flow plus Examples #1–#3, empty dequeue, purge + age.

## Landmines to avoid

| Landmine | Mitigation |
|----------|------------|
| **Changing legacy logic in R1** | Spec forbids it. Only add tests + docs until a later round explicitly asks for code changes. |
| **Assuming `age()` is “wrong”** | Legacy returns **`0`**; match reality in tests unless the challenge updates. |
| **Timestamp type drift** | Challenge uses **strings** `'YYYY-MM-DD HH:MM:SS'`; keep tests consistent (`str` or match `TaskSubmission` expectations). |
| **Dequeue shape in tests** | `run_queue` compares to `TaskDispatch`; production runner uses `dict` — behaviour is the same ordering; don’t confuse the two when debugging. |
| **Duplicate literals for the same instant** | One module-level noon string for every “12:00:00” case. |

## Pre-deploy review (landmines and over-engineering)

Run this pass before **`deploy`** (and after any edit). See also [README — Pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering).

**Landmines**

- [ ] Spec vs code: still obeying round rules (e.g. R1 = **no** legacy logic changes)?
- [ ] Copy vs tests: any new natural-language gotcha (HLO-style literal vs parameter)?
- [ ] Types on the wire: `TaskSubmission` / runner `dict` vs test `TaskDispatch` — same ordering, different shape?
- [ ] Constants: one source of truth for shared timestamps / magic strings?
- [ ] Stubs: e.g. `age() == 0` — “fixing” without a spec change?

**Over-engineering**

- [ ] Smallest change: extra helpers / tests only where they document behaviour or prevent regressions?
- [ ] No duplicate tests that assert the same fact two ways without reason?
- [ ] No speculative features “for later rounds”?

## Checklist

- [x] Encode **Example #1** (Rule of 3) as a `run_queue` scenario (or explicit asserts on `QueueSolutionEntrypoint`).
- [x] Encode **Example #2** (timestamp ordering).
- [x] Encode **Example #3** (dependencies / `credit_check`).
- [x] Optional: `purge` clears + `size` 0; `dequeue` on empty → `None`; `age` matches current legacy.
- [x] `pytest` green for `test/solution_tests/IWC/`
- [x] Pre-deploy review (landmines + over-engineering) for this round
- [x] **`deploy`** (no production logic edits for R1)
