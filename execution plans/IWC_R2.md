# IWC Round 2 — Task deduplication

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

- **`test_iwc_r2_example_deduplication`** — mirrors the challenge example (sizes 1, 1, 2; dequeue order `bank_statements` then `id_verification`).
- R1 scenario tests must stay green (regression).

## Landmines

| Risk | Mitigation |
|------|------------|
| Dedup breaks dependency expansion | Dedup runs **per task** in the same order as before (deps then item). |
| Tie-breaking | Documented `(timestamp, prefer_existing)` for equal times. |
| `dequeue` sort key uses raw `timestamp` | Unchanged from legacy; str ISO compares consistently in R1/R2 examples. |

## Checklist

- [x] Implement dedup in `queue_solution_legacy.py`
- [x] Add R2 example test; R1 tests still pass
- [x] Pre-deploy review (see README)
- [ ] **`deploy`**
