# IWC Round 3 — Deprioritizing bank statements

> **Next round:** [IWC_R4.md](./IWC_R4.md) — real **`age()`** (oldest→newest gap in seconds).

Design notes for [challenges/IWC_R3.txt](../challenges/IWC_R3.txt). Tests: `test/solution_tests/IWC/`.

Work **functional**, **unambiguous**, and **Pythonic**; [README working standards](./README.md#working-standards). Pre-deploy: [README — Pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering).

> **Previous:** [IWC_R2.md](./IWC_R2.md) (deduplication).

## New requirement (summary)

- **`bank_statements`** tasks must run **later** than other work for the same customer, and must not block other customers when possible.
- **&lt; 3 tasks for that user (no Rule of 3):** their `bank_statements` row must sit at the **end of the global queue** (after everyone else’s non–bank-statements work that sorts ahead by existing rules).
- **Rule of 3 applies for that user:** among that user’s boosted tasks, **`bank_statements` must come after all of their other providers** (still within the same priority tier as today’s metadata).

All prior rules remain: Rule of 3, timestamp ordering, dependency resolution, deduplication.

## Implementation plan

- **File:** [`lib/solutions/IWC/queue_solution_legacy.py`](../lib/solutions/IWC/queue_solution_legacy.py) — extend the **`dequeue`** sort key **after** existing priority / `group_earliest_timestamp` metadata is computed (same place as today’s `sort`).
- **Extra sort key (ascending = earlier dequeue):**
  - **`0`** — not `bank_statements`, or any task that should not be tail-penalized under R3.
  - **`1`** — `bank_statements` when that user has **≥ 3** tasks (Rule of 3): after the user’s non–`bank_statements` tasks that share the same `(priority, group_earliest)` ordering.
  - **`2`** — `bank_statements` when that user has **&lt; 3** tasks: after **all** tasks with bucket `0` or `1` at the same `(priority, group_earliest)` level (global “hold back” effect in the published example).
- **Tie within bucket:** keep using **`_timestamp_for_task`** as the final key (and rely on **stable sort** for equal timestamps, same as today).

Optional small cleanup: use **`_timestamp_for_task`** when computing each user’s earliest timestamp for Rule of 3 (same as dedup path) to avoid `str` vs `datetime` drift.

## Example to lock in tests

From the challenge (sizes 1 → 2 → 3):

1. `bank_statements` user 1 @ `12:00:00`
2. `id_verification` user 1 @ `12:01:00`
3. `companies_house` user 2 @ `12:02:00`  
   Dequeue: `id_verification` u1 → `companies_house` u2 → `bank_statements` u1.

## Landmines / gotchas

| Risk | Mitigation |
|------|------------|
| Break R1 / R2 regressions | Run full `test/solution_tests/IWC/` after sort-key change. |
| “Global end” misread as only same-user | Example shows **user 2** between user 1’s idv and user 1’s bs — bucket `2` must sort **after** bucket `0` globally for that priority tier. |
| Stable sort on equal timestamps | R1 Example #1 relies on order among equal-ts non-BS; keep Python’s **stable** `sort` and avoid reordering metadata pass unnecessarily. |

## Final pass — landmines and gotchas

1. **Bucket only applies after `(priority, group_earliest)`** — A `bank_statements` task in bucket `2` still **wins over** another customer’s work if it sits in a **better priority tier** (e.g. **HIGH** from Rule of 3 vs **NORMAL**). R3 does not flatten the whole queue “BS always last globally” across tiers.

2. **Provider name is exact** — Only **`"bank_statements"`** (as registered) is deprioritized. Typos or aliases would silently get bucket `0`.

3. **Threshold is `len(user_tasks) >= 3`** — Exactly **three** tasks for that user flips Rule of 3 and moves their BS from bucket `2` to **`1`** (tail among their boosted set, not global tail).

4. **R2 narrative vs R3 code** — With R3 live, the **IWC_R2** dequeue story for “&lt;3 tasks + BS + other provider” is **`id_verification` before `bank_statements`**, not the R2 PDF line order. Tests document **current** product behaviour.

5. **Dedup still re-appends the winner to the tail** — Same as R2: resolving a duplicate can **move** a surviving row to the end of `_queue` before `dequeue` sorts.

6. **`dequeue` mutates every row’s `metadata` each call** — Priority / `group_earliest` are rewritten in place; debugging “why did priority flip?” often means **re-read that loop**, not the original enqueue snapshot.

7. **`group_earliest_timestamp` for Rule of 3** — Still taken from **`earliest_task.timestamp`** (raw field on the winning `TaskSubmission`). Mixed `str` / `datetime` in one queue could still make `group_earliest` comparisons odd; the happy path is ISO **strings** everywhere.

8. **Stable sort ties** — Equal `(priority, group_earliest, bucket, parsed_ts)` keeps **list order**; R1’s “same second” queue relies on that.

> **Next round:** [IWC_R4.md](./IWC_R4.md) — implement real **`age()`** (oldest→newest gap in seconds).

## Checklist

- [x] Implement `_bank_statements_tail_bucket` (or equivalent) and extend `dequeue` sort tuple
- [x] Add `test_iwc_r3_example_deprioritize_bank_statements` (literal timestamps from brief)
- [x] `pytest` full `test/solution_tests/`
- [x] Pre-deploy review (README)
- [x] **`deploy`**

