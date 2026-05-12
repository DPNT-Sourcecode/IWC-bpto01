# IWC Round 5 — Time-sensitive bank statements

Design notes for [challenges/IWC_R5.txt](../challenges/IWC_R5.txt). Tests: `test/solution_tests/IWC/`.

Work **functional**, **unambiguous**, and **Pythonic**; [README working standards](./README.md#working-standards). Pre-deploy: [README — Pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering).

> **Previous:** [IWC_R4.md](./IWC_R4.md) (queue internal `age()`).

## New requirement (summary)

- **Final IWC round** — completing this round finishes the IWC challenge; review before **`deploy`**.
- **`bank_statements`** tasks that have been waiting “too long” may **jump forward** in the queue, **ahead of tasks that would normally win** (e.g. Ro3 / other priority effects), **but never ahead of any task whose `timestamp` is strictly older** than that bank statement’s timestamp.
- If a bank statement is **not** “too old”, **IWC_R3** deprioritization behaves as today.
- **Tie-break (explicit):** when the spec says two tasks tie, **FIFO** (earlier enqueue order). Example #2: two `bank_statements` at the same timestamp — **user 2 before user 1** because user 2 was enqueued first.

## Stricter platform requirements (how we adhere)

The brief raises the bar beyond “make the examples pass” in three concrete ways:

1. **Mandatory ordering pipeline (lines 48–50)** — *“While dequeuing, **before** the queue is ordered, the system **must check** if there is a `bank_statements` task to be prioritised.”*  
   **Adherence:** Implement a **dedicated pass** at the start of **`dequeue`** (after `size == 0` guard, **before** `list.sort`) that computes **`max_ts`**, evaluates **stale ≥ 300s** per `bank_statements` row, and writes an explicit per-task marker (e.g. `metadata["time_sensitive_bs"]`) or equivalent **visible** state. The **`sort` key must read that result** — not “discover” promotion only implicitly inside a lambda — so the code structure matches the spec’s **check-then-order** sequence.

2. **FIFO is normative, not optional (lines 49–52)** — *“In case of a **tie** between two tasks, they **must** be dequeued according to … **FIFO**.”*  
   **Adherence:** Do **not** rely on accident of `list` order or stable sort alone. Assign a monotonic **`enqueue_seq`** at enqueue time (survives dedup winner retention) and include it in the final sort tuple wherever ties are possible, especially **same-timestamp `bank_statements`** (Example #2).

3. **Final submission / quality gate (lines 63–64)** — *Completing this round **completes the challenge**; be **happy with your code** before deploying.*  
   **Adherence:** Before **`deploy`**: full **`pytest test/solution_tests/`**, [README pre-deploy review](./README.md#pre-deploy-review-landmines-and-over-engineering), re-read **`challenges/IWC_R5.txt`**, and a quick **self-review** of `dequeue` (read path end-to-end) — this round has no “iterate with cheap penalties” safety implied by the copy.

## Locking definitions (from examples + copy)

**“Internal age” for a `bank_statements` task (working interpretation to validate against examples):**

- After each enqueue snapshot, let **`max_ts`** = **maximum** of `_timestamp_for_task(t)` over **all** tasks currently in `_queue`.
- For each task **`T`** with `T.provider == "bank_statements"`, define  
  **`stale_seconds = (max_ts - _timestamp_for_task(T)).total_seconds()`** (non-negative in sane data).
- **Time-sensitive** when **`stale_seconds >= 300`** (5 minutes), matching Example #1 (“more than 5 minutes older than” the newest contrast row — there, `companies_house` at `12:07` vs `bank_statements` at `12:01`).

If server tests disagree, adjust this definition first (e.g. wall clock vs newest-in-queue) using **Expected vs Actual**.

**Promotion vs timestamp wall:**

- Build dequeue ordering so **every** task with **`timestamp` strictly before** a promoted BS still sorts **before** that BS.
- Promoted BS may move **before** tasks with **newer** timestamps that would otherwise beat it (per Example #1 vs R3 alone).

## Implementation plan (high level)

1. **Hook point** — Spec says: *“While dequeuing, **before** the queue is ordered, the system must check…”* → implement detection in **`dequeue`**, **before** the existing **`sort`**, on a copy of the logic or in the metadata pass you already have.
2. **Mark candidates** — For each `bank_statements` row, compute **`stale_seconds`** vs **`max_ts`**; if `>= 300`, set a **per-dequeue** flag on `metadata` (e.g. `time_sensitive_bs: True`) or derive an extra **sort key tier** so promoted rows bubble appropriately **without** breaking older-timestamp constraints.
3. **Sort key** — When **any** stale `bank_statements` row exists, use **timestamp-first** ordering so a sensitive BS at time **T** cannot sort before a task with timestamp **&lt; T** (this failed with a single “sensitive tier beats all non-sensitive” prefix when multiple sensitive BS had different timestamps). Within the same instant, lane **`0`** = time-sensitive BS (then `enqueue_seq`), lane **`1`** = everyone else (then legacy Ro3 / R3 tuple + `enqueue_seq`). When **no** stale BS, keep the legacy `(priority, group_earliest, bs_bucket, timestamp, enqueue_seq)` sort unchanged.
4. **FIFO counter** — Add a monotonic **`Queue._enqueue_seq`** incremented on each successful logical enqueue (after dedup append) so every `TaskSubmission` carries stable order for ties.
5. **Tests** — Encode **Example #1** and **Example #2** full dequeue sequences from [`challenges/IWC_R5.txt`](../challenges/IWC_R5.txt) with literal timestamps; keep **IWC_R1–R4** regression tests green.

## Landmines / gotchas

| Risk | Mitigation |
|------|------------|
| **Wrong “internal age” definition** | Derive from **Expected vs Actual** if tests fail; document the chosen formula in this file. |
| **Breaking R3 / Ro3 / dedup** | Promotion is an **extra** layer; keep existing helpers; add tests, don’t delete R1–R4 coverage. |
| **FIFO only “when spec says tie”** | Example #2 same timestamp BS — need **explicit sequence** key; do not rely on Python `list.sort` stability alone unless you also prove it matches enqueue order after dedup moves. |
| **300 seconds inclusive?** | Spec says “5 minutes **or more**” → treat **`>= 300`** as sensitive (confirm with tests). |
| **`min_sensitive_ts` / “sensitive beats all” tier** | A sensitive BS at **12:10** must **not** sort before a non-BS at **12:05**; avoid a flat `(sensitive_lane, …)` that ranks every sensitive row ahead of every non-sensitive row regardless of timestamps. Prefer **timestamp-primary** keys whenever the stale-BS path is active. |
| **Sort reads `time_sensitive_bs`** | After the detection pass, **`list.sort` should branch on `task.metadata["time_sensitive_bs"]`** so the “check then order” pipeline is visible in one place. |
| **Same timestamp: sensitive BS vs other** | With timestamp-first keys, same instant uses lane **0** (sensitive BS) before lane **1** (others). The brief does not spell this out; if **`deploy`** disagrees, flip lane order at equal `ts` or add explicit FIFO-only for that case per **Expected vs Actual**. |
| **`age()` metric** | Still global max−min per R4; do not confuse with **per-task stale** unless a test ties them together. |

## Checklist

- [x] Confirm stale formula against Example #1 / #2 (adjust if server feedback differs)
- [x] Implement detection + sort/FIFO extensions in `queue_solution_legacy.py`
- [x] Add `test_iwc_r5_example_one` and `test_iwc_r5_example_two` (or one parametrized table)
- [x] `pytest` full `test/solution_tests/`
- [ ] Pre-deploy review (README)
- [ ] **`deploy`** (final IWC submission)


