# IWC Round 4 — Queue internal age

> **Next round:** [IWC_R5.md](./IWC_R5.md) — time-sensitive `bank_statements` + FIFO ties (final IWC round).

Design notes for [challenges/IWC_R4.txt](../challenges/IWC_R4.txt). Tests: `test/solution_tests/IWC/`.

Work **functional**, **unambiguous**, and **Pythonic**; [README working standards](./README.md#working-standards). Pre-deploy: [README — Pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering).

> **Previous:** [IWC_R3.md](./IWC_R3.md) (deprioritize `bank_statements`).

## New requirement (summary)

- **`age()`** must return the **gap in whole seconds** between the **oldest** and **newest** task timestamps currently in the queue (using each task’s own `timestamp` field, parsed consistently).
- **Empty queue → `0`** (challenge text; also natural when min/max would be undefined).

All prior rules remain (Rule of 3, timestamp ordering, dependencies, dedup, bank-statements buckets).

## Implementation plan

- **File:** [`lib/solutions/IWC/queue_solution_legacy.py`](../lib/solutions/IWC/queue_solution_legacy.py) — replace the stub **`age`** property (today always **`0`**) with a real computation over **`self._queue`**.
- **Reuse** **`_timestamp_for_task`** for parsing so `str` / `datetime` behave like **`enqueue`** / **`dequeue`** sort.
- **Formula:** if `len(self._queue) == 0` → **`0`**; else **`int((max(ts) - min(ts)).total_seconds())`** (non-negative for sane clocks).
- **Single-task queue:** oldest == newest → **`0`** seconds (consistent with “gap between oldest and newest” when they coincide).

## Example to lock in tests

From the challenge:

1. `id_verification` user 1 @ `2025-10-20 12:00:00` → size 1  
2. `id_verification` user 2 @ `2025-10-20 12:05:00` → size 2  
3. **`age()` → `300`** (5 minutes).

## Landmines / gotchas

| Risk | Mitigation |
|------|------------|
| **Off-by-one on inclusivity** | Spec is **gap** between extremes, not “count of steps”; two tasks 5 minutes apart → **300** seconds. |
| **Empty vs single-task** | Both return **`0`**; tests should cover both plus the two-task example. |
| **Mixed naive datetimes** | Stay on parsed **naive** UTC-style strings as in prior rounds; avoid mixing offset-aware unless the platform sends them. |
| **Tests still expecting “legacy stub 0”** | After R4, any scenario with **two different timestamps** in the queue may yield **non-zero** `age()` — update assertions and docstrings. |
| **`age` is a property on `Queue`, method on entrypoint** | [`queue_solution_entrypoint.py`](../lib/solutions/IWC/queue_solution_entrypoint.py) already exposes **`age()`** calling **`self._queue.age`** — no signature change. |

## Final pass — gotchas

1. **`int(...)` truncates** — Sub-second spread becomes **`0`** even with two tasks. The brief only discusses **minute**-level gaps; if the server uses second-level noise, behaviour is still “whole seconds toward zero.”

2. **Clock sanity** — **`newest - oldest`** is assumed **≥ 0**. If malformed timestamps ever made **`newest < oldest`**, you would get a **negative** age unless you clamp (not required by the current spec).

3. **Only `TaskSubmission.timestamp`** — **`age`** ignores **`metadata`** and Rule-of-3 bookkeeping; it is purely “what timestamps sit in `_queue` right now,” which matches the challenge wording.

4. **Same instant everywhere** — R1-style “all `12:00:00`” queues report **`0`** age even with many tasks; that is consistent with “gap between oldest and newest” when all instants coincide.

5. **Aware vs naive datetimes** — **`_timestamp_for_task`** strips to naive for `datetime` inputs. Mixing **offset-aware** and **naive** in one queue could make **`min`/`max`** raise; the happy path is **ISO strings without offsets** (as in examples).

6. **Snapshot semantics** — **`age()`** reflects the queue **between** operations; after **`dequeue`** removes the head, the span can **shrink or jump** because the oldest row may disappear.

## Checklist

- [x] Implement `Queue.age` computation in `queue_solution_legacy.py`
- [x] Add `test_iwc_r4_example_queue_age`; refresh IWC tests that assumed age always `0` when inappropriate
- [x] `pytest` full `test/solution_tests/`
- [x] Pre-deploy review (README)
- [x] **`deploy`**

