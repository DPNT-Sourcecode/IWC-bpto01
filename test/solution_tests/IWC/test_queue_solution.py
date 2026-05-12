from __future__ import annotations

from solutions.IWC.queue_solution_entrypoint import QueueSolutionEntrypoint
from solutions.IWC.task_types import TaskSubmission

from .utils import (
    call_age,
    call_dequeue,
    call_enqueue,
    call_size,
    iso_ts,
    run_queue,
)

# Noon string from challenges/IWC_R1.txt (Examples #1 and #3; “older” side of Example #2).
_TS_NOON = "2025-10-20 12:00:00"
_TS_NEWER = "2025-10-20 12:05:00"


def test_enqueue_size_dequeue_flow() -> None:
    run_queue([
        call_enqueue("companies_house", 1, iso_ts(delta_minutes=0)).expect(1),
        call_size().expect(1),
        call_dequeue().expect("companies_house", 1),
    ])


def test_iwc_r1_example_rule_of_three() -> None:
    """IWC_R1 Example #1 — user with 3+ tasks is prioritised ahead of others."""
    run_queue([
        call_age().expect(0),
        call_enqueue("companies_house", 1, _TS_NOON).expect(1),
        call_enqueue("bank_statements", 2, _TS_NOON).expect(2),
        call_enqueue("id_verification", 1, _TS_NOON).expect(3),
        call_enqueue("bank_statements", 1, _TS_NOON).expect(4),
        call_dequeue().expect("companies_house", 1),
        call_dequeue().expect("id_verification", 1),
        call_dequeue().expect("bank_statements", 1),
        call_dequeue().expect("bank_statements", 2),
    ])


def test_iwc_r1_example_timestamp_ordering() -> None:
    """IWC_R1 Example #2 — older timestamp dequeues first when competing."""
    run_queue([
        call_enqueue("bank_statements", 1, _TS_NEWER).expect(1),
        call_enqueue("bank_statements", 2, _TS_NOON).expect(2),
        call_dequeue().expect("bank_statements", 2),
        call_dequeue().expect("bank_statements", 1),
    ])


def test_iwc_r1_example_dependency_resolution() -> None:
    """IWC_R1 Example #3 — credit_check pulls in companies_house first."""
    run_queue([
        call_enqueue("credit_check", 1, _TS_NOON).expect(2),
        call_dequeue().expect("companies_house", 1),
        call_dequeue().expect("credit_check", 1),
    ])


def test_iwc_r2_example_deduplication() -> None:
    """IWC_R2 dedup keeps earliest BS; IWC_R5 promotes stale BS (>=300s vs max queue ts) before idv."""
    run_queue([
        call_enqueue("bank_statements", 1, _TS_NOON).expect(1),
        call_enqueue("bank_statements", 1, _TS_NEWER).expect(1),
        call_enqueue("id_verification", 1, _TS_NEWER).expect(2),
        call_dequeue().expect("bank_statements", 1),
        call_dequeue().expect("id_verification", 1),
    ])


def test_iwc_r3_example_deprioritize_bank_statements() -> None:
    """IWC_R3 Example — bank_statements held back vs other providers / other users."""
    ts_bs = "2025-10-20 12:00:00"
    ts_idv = "2025-10-20 12:01:00"
    ts_ch = "2025-10-20 12:02:00"
    run_queue([
        call_enqueue("bank_statements", 1, ts_bs).expect(1),
        call_enqueue("id_verification", 1, ts_idv).expect(2),
        call_enqueue("companies_house", 2, ts_ch).expect(3),
        call_dequeue().expect("id_verification", 1),
        call_dequeue().expect("companies_house", 2),
        call_dequeue().expect("bank_statements", 1),
    ])


def test_iwc_r4_example_queue_age() -> None:
    """IWC_R4 Example — age is seconds between oldest and newest task timestamps."""
    ts_a = "2025-10-20 12:00:00"
    ts_b = "2025-10-20 12:05:00"
    run_queue([
        call_enqueue("id_verification", 1, ts_a).expect(1),
        call_age().expect(0),
        call_enqueue("id_verification", 2, ts_b).expect(2),
        call_age().expect(300),
    ])


def test_iwc_r5_example_one_time_sensitive_bs() -> None:
    """IWC_R5 Example #1 — stale bank_statements promoted before CH but not before older idv."""
    run_queue([
        call_enqueue("id_verification", 1, "2025-10-20 12:00:00").expect(1),
        call_enqueue("bank_statements", 2, "2025-10-20 12:01:00").expect(2),
        call_enqueue("companies_house", 3, "2025-10-20 12:07:00").expect(3),
        call_dequeue().expect("id_verification", 1),
        call_dequeue().expect("bank_statements", 2),
        call_dequeue().expect("companies_house", 3),
    ])


def test_iwc_r5_example_two_fifo_same_timestamp_bs() -> None:
    """IWC_R5 Example #2 — FIFO for same-timestamp bank_statements; stale BS ordering vs Ro3."""
    run_queue([
        call_enqueue("id_verification", 1, "2025-10-20 12:00:00").expect(1),
        call_enqueue("bank_statements", 2, "2025-10-20 12:02:00").expect(2),
        call_enqueue("bank_statements", 1, "2025-10-20 12:02:00").expect(3),
        call_enqueue("companies_house", 1, "2025-10-20 12:03:00").expect(4),
        call_enqueue("companies_house", 3, "2025-10-20 12:10:00").expect(5),
        call_dequeue().expect("id_verification", 1),
        call_dequeue().expect("bank_statements", 2),
        call_dequeue().expect("bank_statements", 1),
        call_dequeue().expect("companies_house", 1),
        call_dequeue().expect("companies_house", 3),
    ])


def test_iwc_r5_older_non_bs_before_later_sensitive_bs() -> None:
    """Stale BS must not pass non-BS tasks with strictly older timestamps (timestamp wall)."""
    run_queue([
        call_enqueue("bank_statements", 1, "2025-10-20 12:00:00").expect(1),
        call_enqueue("id_verification", 2, "2025-10-20 12:05:00").expect(2),
        call_enqueue("bank_statements", 3, "2025-10-20 12:10:00").expect(3),
        call_enqueue("companies_house", 4, "2025-10-20 12:15:00").expect(4),
        call_dequeue().expect("bank_statements", 1),
        call_dequeue().expect("id_verification", 2),
        call_dequeue().expect("bank_statements", 3),
        call_dequeue().expect("companies_house", 4),
    ])


def test_dequeue_empty_returns_none() -> None:
    q = QueueSolutionEntrypoint()
    assert q.age() == 0
    assert q.dequeue() is None


def test_purge_clears_queue() -> None:
    """Single-task age is 0; purge clears; dequeue then returns None."""
    q = QueueSolutionEntrypoint()
    assert q.age() == 0
    n = q.enqueue(
        TaskSubmission(provider="companies_house", user_id=1, timestamp=iso_ts(delta_minutes=0)),
    )
    assert n == 1
    assert q.age() == 0
    assert q.purge() is True
    assert q.size() == 0
    assert q.dequeue() is None


