# IWC Round 2 — Task deduplication

> **Next round:** [IWC_R3.md](./IWC_R3.md) — deprioritize `bank_statements` (dequeue order for &lt;3-task users can change vs R2-only narrative).

Design notes for [challenges/IWC_R2.txt](../challenges/IWC_R2.txt). Tests: `test/solution_tests/IWC/`.

Work **functional**, **unambiguous**, and **Pythonic**; details in [README.md](./README.md#working-standards). Pre-deploy checklist: [README — Pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering).

## Relationship to IWC_R1

- **R1:** Read-only on legacy — learn Rule of 3, timestamp ordering, dependency resolution.
- **R2:** **May change implementation** (signatures unchanged). New rule: **at most one** `(user_id, provider)` in the queue; duplicates resolved by **Timestamp Ordering** — **keep the older timestamp**, drop the newer duplicate enqueue.

## Implementation (this repo)

- **File:** [`lib/solutions/IWC/queue_solution_legacy.py`](../lib/solutions/IWC/queue_solution_legacy.py) — `Queue._enqueue_respecting_dedup` runs for each task in the existing dependency-expanded `enqueue` loop so dependencies dedupe the same way.

## Chosen dedup rule

- For each enqueue step (each task after dependency expansion), consider existing queue tasks with the same **`(user_id, provider)`**.
- **Winner** = task with **minimum** parsed timestamp; **tie** (same instant) → keep the task **already in the queue** (incoming treated as duplicate only when strictly newer would be wrong — tie uses `(ts, 0)` for existing vs `(ts, 1)` for incoming so existing wins).
- Remove all queue entries with that key, then append the winner.

## Tests

- **`test_iwc_r2_example_deduplication`** — sizes match IWC_R2; dequeue order follows **IWC_R3** when user has &lt;3 tasks (`id_verification` before `bank_statements`).
- R1 scenario tests must stay green (regression).

## Landmines

| Risk | Mitigation |
|------|------------|
| Dedup breaks dependency expansion | Dedup runs **per task** in the same order as before (deps then item). |
| Tie-breaking | Documented `(timestamp, prefer_existing)` for equal times. |
| `dequeue` sort key uses raw `timestamp` | Unchanged from legacy; str ISO compares consistently in R1/R2 examples. |

## Final pass — landmines and gotchas

1. **Winner moved to tail** — After dedup, the surviving task is **`append`ed**. If it already lived earlier in `_queue`, its **relative position vs other keys** can change (only matters if server assumes FIFO among unrelated pairs). R2 example and R1 regression tests still pass.

2. **`dequeue` vs `_timestamp_for_task`** — `dequeue` still sorts user batches with **`key=lambda t: t.timestamp`** (raw field), while dedup uses **`_timestamp_for_task`** (parses strings). If the platform ever mixes **`str`** and **`datetime`** on one queue, ordering could disagree with dedup. Today payloads are ISO strings or consistent types.

3. **Tie-break uses object identity** — `0 if t is not task else 1` ties the pool to the **current** `task` argument. That is correct for “prefer incumbent on equal timestamp”; it would be wrong if the runner ever passed a **reused** `TaskSubmission` instance equal to one already in `_queue` (unlikely).

4. **Invariant** — We assume the queue never holds two rows for the same `(user_id, provider)` except transiently inside `_enqueue_respecting_dedup`; after each call, at most one remains.

5. **Unknown provider** — Still no dependency expansion; dedup only touches registered `(user_id, provider)` keys.

> **Next round:** [IWC_R3.md](./IWC_R3.md) — deprioritize `bank_statements`; adjust `dequeue` ordering.

## Checklist

- [x] Implement dedup in `queue_solution_legacy.py`
- [x] Add R2 example test; R1 tests still pass
- [x] Pre-deploy review (see README)
- [x] **`deploy`**


